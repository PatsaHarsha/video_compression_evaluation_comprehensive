import subprocess
import re
import os
import csv
import logging
from collections import defaultdict
import multiprocessing
import sys

# Windows Unicode output fix for emojis
sys.stdout.reconfigure(encoding='utf-8')

# =========================
# LOGGING SETUP
# =========================
logging.basicConfig(
    filename='../results/report.txt',
    filemode='a',
    format='%(asctime)s - %(processName)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    encoding='utf-8'
)

def log_and_print(msg, level='info'):
    print(msg)
    if level == 'info':
        logging.info(msg)
    else:
        logging.error(msg)
        
# =========================
# EVALUATION METRICS
# =========================
def evaluate_video(args):
    original, encoded, encoder_name = args
    if not os.path.exists(original) or not os.path.exists(encoded):
        return (False, None, f"❌ Missing files: {original} or {encoded}")
    
    size_mb = os.path.getsize(encoded) / (1024 * 1024)
    
    # 1. Get bitrate
    cmd_bitrate = [
        "ffprobe", "-v", "error", "-show_entries", "format=bit_rate",
        "-of", "default=noprint_wrappers=1:nokey=1", encoded
    ]
    br_res = subprocess.run(cmd_bitrate, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        bitrate_kbps = float(br_res.stdout.strip()) / 1000
    except ValueError:
        bitrate_kbps = 0.0

    # 2. Get PSNR
    cmd_psnr = [
        "ffmpeg", "-i", encoded, "-i", original,
        "-lavfi", "psnr", "-f", "null", "-"
    ]
    psnr_res = subprocess.run(cmd_psnr, stderr=subprocess.PIPE, text=True)
    psnr_match = re.search(r"average:([0-9.]+)", psnr_res.stderr)
    psnr_val = float(psnr_match.group(1)) if psnr_match else 0.0

    # 3. Get SSIM
    cmd_ssim = [
        "ffmpeg", "-i", encoded, "-i", original,
        "-lavfi", "ssim", "-f", "null", "-"
    ]
    ssim_res = subprocess.run(cmd_ssim, stderr=subprocess.PIPE, text=True)
    ssim_match = re.search(r"All:([0-9.]+)", ssim_res.stderr)
    ssim_val = float(ssim_match.group(1)) if ssim_match else 0.0

    result_dict = {
        "video_name": os.path.basename(original),
        "encoder": encoder_name,
        "size_MB": size_mb,
        "bitrate_kbps": bitrate_kbps,
        "psnr": psnr_val,
        "ssim": ssim_val
    }
    
    msg = f"✅ Evaluated {os.path.basename(encoded)}: PSNR={psnr_val:.2f}, SSIM={ssim_val:.4f}, Size={size_mb:.2f}MB, Bitrate={bitrate_kbps:.2f}kbps"
    return (True, result_dict, msg)

# =========================
# MAIN EVALUATION
# =========================
def main():
    log_and_print("\n--- STARTING EVALUATION PIPELINE ---")
    
    videos = [
        "../inputs/input_day_1.mp4", "../inputs/input_night_1.mp4",
        "../inputs/input_day_2.mp4", "../inputs/input_night_2.mp4",
        "../inputs/input_day_3.mp4", "../inputs/input_night_3.mp4",
        "../inputs/input_day_4.mp4", "../inputs/input_night_4.mp4",
        "../inputs/input_day_5.mp4", "../inputs/input_night_5.mp4",
        "../inputs/input_day_6.mp4", "../inputs/input_night_6.mp4",
    ]
    encoders = ["h264", "h265", "vp9", "svt_av1"]
    
    tasks = []
    for video in videos:
        for enc in encoders:
            base = os.path.splitext(os.path.basename(video))[0]
            encoded_path = f"../encoded_outputs/{base}_{enc}.mp4"
            tasks.append((video, encoded_path, enc))
            
    workers = min(multiprocessing.cpu_count(), len(tasks))
    log_and_print(f"🚀 Using multiprocessing with {workers} workers for evaluation...")
    
    pool = multiprocessing.Pool(processes=workers)
    results = pool.map(evaluate_video, tasks)
    pool.close()
    pool.join()
    
    csv_file = "../results/evaluation_results.csv"
    csv_data = []
    
    for success, data, msg in results:
        curr_msg = msg.strip()
        log_and_print(curr_msg)
        if success:
            csv_data.append(data)
            
    # Write CSV
    if csv_data:
        keys = ["video_name", "encoder", "size_MB", "bitrate_kbps", "psnr", "ssim"]
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(csv_data)
        log_and_print(f"\n📁 Saved all results to {csv_file}")
            
    # Summary Table
    summary = defaultdict(lambda: {"psnr_sum": 0, "ssim_sum": 0, "size_sum": 0, "count": 0})
    for d in csv_data:
        enc = d["encoder"]
        summary[enc]["psnr_sum"] += d["psnr"]
        summary[enc]["ssim_sum"] += d["ssim"]
        summary[enc]["size_sum"] += d["size_MB"]
        summary[enc]["count"] += 1
        
    log_and_print("\n--- FINAL ENCODER SUMMARY ---")
    for enc, stats in summary.items():
        if stats["count"] > 0:
            avg_psnr = stats["psnr_sum"] / stats["count"]
            avg_ssim = stats["ssim_sum"] / stats["count"]
            avg_size = stats["size_sum"] / stats["count"]
            log_and_print(f"[{enc}] Avg PSNR: {avg_psnr:.2f} | Avg SSIM: {avg_ssim:.4f} | Avg Size: {avg_size:.2f} MB")
            
    # Best findings
    if summary:
        best_comp = min(summary.keys(), key=lambda k: summary[k]["size_sum"]/summary[k]["count"])
        best_psnr = max(summary.keys(), key=lambda k: summary[k]["psnr_sum"]/summary[k]["count"])
        best_ssim = max(summary.keys(), key=lambda k: summary[k]["ssim_sum"]/summary[k]["count"])
        
        log_and_print(f"\n🏆 Best Compression (smallest avg size): {best_comp}")
        log_and_print(f"🏆 Best Quality (highest PSNR): {best_psnr}")
        log_and_print(f"🏆 Best Quality (highest SSIM): {best_ssim}")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
