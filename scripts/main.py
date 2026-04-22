import subprocess
import os
import time
from multiprocessing import Pool, cpu_count
import sys

# Windows Unicode output fix for emojis
sys.stdout.reconfigure(encoding='utf-8')

# =========================
# INPUT VIDEOS (12 total)
# =========================
videos = [
    "../inputs/input_day_1.mp4", "../inputs/input_night_1.mp4",
    "../inputs/input_day_2.mp4", "../inputs/input_night_2.mp4",
    "../inputs/input_day_3.mp4", "../inputs/input_night_3.mp4",
    "../inputs/input_day_4.mp4", "../inputs/input_night_4.mp4",
    "../inputs/input_day_5.mp4", "../inputs/input_night_5.mp4",
    "../inputs/input_day_6.mp4", "../inputs/input_night_6.mp4",
]

# =========================
# ENCODERS (FAST + BALANCED)
# =========================
encoders = {
    "h264": ["-c:v", "libx264", "-crf", "23", "-preset", "veryfast"],
    "h265": ["-c:v", "libx265", "-crf", "28", "-preset", "veryfast"],
    "vp9":  ["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-deadline", "good", "-cpu-used", "4"],
    "svt_av1": ["-c:v", "libsvtav1", "-crf", "30", "-preset", "10"]
}

OUTPUT_DIR = "../encoded_outputs"
LOG_FILE = "../results/report.txt"

# =========================
# LOG FUNCTION
# =========================
def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    message = f"[{timestamp}] {msg}"
    print(message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(message + "\n")

# =========================
# CHECK VALID VIDEO
# =========================
def is_valid_video(file):
    if not os.path.exists(file) or os.path.getsize(file) == 0:
        return False
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        file
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return result.returncode == 0 and result.stdout.strip() != ""

# =========================
# ENCODE FUNCTION
# =========================
def process_task(args):
    video, name, params = args

    output_file = f"{OUTPUT_DIR}/{os.path.splitext(video)[0]}_{name}.mp4"

    # Skip valid existing files
    if os.path.exists(output_file) and os.path.getsize(output_file) > 0 and is_valid_video(output_file):
        log(f"⏭️ Skipped: {output_file}")
        return

    cmd = [
        "ffmpeg", "-y",
        "-i", video,
        *params,
        "-c:a", "copy",
        output_file
    ]

    log(f"▶ Encoding {video} with {name}")
    start = time.time()

    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    end = time.time()

    if result.returncode == 0 and os.path.exists(output_file):
        size = os.path.getsize(output_file) / (1024 * 1024)
        log(f"✅ Done: {output_file} | Size: {size:.2f} MB | Time: {end-start:.2f}s")
    else:
        log(f"❌ Failed: {output_file}")

# =========================
# MAIN
# =========================
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    log("===== STARTED / RESUMED PROCESS (4 ENCODERS) =====")

    tasks = []
    for video in videos:
        if not os.path.exists(video):
            log(f"❌ Missing input: {video}")
            continue

        for name, params in encoders.items():
            tasks.append((video, name, params))

    # Use half CPU cores (stable performance)
    workers = max(1, cpu_count() // 2)
    log(f"⚡ Using {workers} parallel workers")

    with Pool(workers) as p:
        p.map(process_task, tasks)

    log("🚀 ALL ENCODING COMPLETED (4 ENCODERS)")

# =========================
# RUN
# =========================
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()