# Video Compression Pipeline Evaluation

A high-performance, Python-driven video compression pipeline that leverages multiprocessing and FFmpeg to encode, benchmark, and evaluate multiple modern codec standards (H.264, H.265, VP9, SVT-AV1) across day and night video inputs.

## Directory Structure

* **`inputs/`**: Contains the raw, original source footage (`input_day_*.mp4`, `input_night_*.mp4`), split for diverse evaluation conditions.
* **`encoded_outputs/`**: The primary output directory for the active evaluation dataset, containing precisely formatted variations of all source videos.
* **`results/`**: Output directory for analytics, hosting the raw `evaluation_results.csv`, consolidated `report.txt`, and generated Python plot graphics.
* **`scripts/`**: Houses the execution logic, spanning generation (`main.py`), benchmarking (`evaluate.py`), and visualization (`plot_results.py`).
* **`encoded_outputs_archive/`**: Safely stores legacy or discarded codec benchmarks from earlier tests to guarantee a clean active evaluation pool.

## Setup Instructions

1. **Install FFmpeg**: Ensure you have [FFmpeg](https://ffmpeg.org/download.html) installed globally and mapped within your system's PATH. Confirm that your build explicitly includes `libx264`, `libx265`, `libvpx-vp9`, and `libsvtav1`.
2. **Install Python Dependencies**: 
   Ensure you have Python 3.7+ installed. Then install the necessary statistical and graphical libraries:
   ```bash
   pip install pandas matplotlib
   ```

## How to Run

Navigate into the `scripts` directory to execute the pipeline locally:
```bash
cd scripts
```

**Step 1: Run Encoding**
Executes parallelized multiprocessing logic to churn the four major codecs across all root inputs inside `inputs/`. Safely skips any previously established files to effectively resume broken pipelines.
```bash
python main.py
```

**Step 2: Compute Metrics**
Uses FFprobe and FFmpeg's `psnr`/`ssim` filters to compute Bitrate, Size, PSNR, and SSIM benchmarks across all video pairings.
```bash
python evaluate.py
```

**Step 3: Generate Graphs**
Ingests the raw CSV file to produce presentation-grade `matplotlib` graphic metrics at native 300 DPI layout.
```bash
python plot_results.py
```

## Outputs

All outcomes are populated explicitly inside the `results/` folder:
* `evaluation_results.csv`: Contains tabular benchmarking data holding the size (MB), bitrate (kbps), PSNR, and SSIM per encoding format.
* `size_vs_psnr.png`, `size_comparison.png`, `ssim_comparison.png`: The visual graphical analytic arrays.
* `report.txt`: Rolling execution log spanning generated outputs, errors, file movements, and overall pipeline performance summaries.

## Summary of Findings

* **H.264**: Achieved the **best perceptual quality** natively (max SSIM scores), effectively preserving structural integrity.
* **H.265**: Maintained the **best compression** bounds seamlessly, providing highly competitive visual quality for notably low MB footprints.
* **VP9**: Logged the **highest PSNR** values systematically, scoring exceptional raw pixel-accuracy against the source targets.
* **SVT-AV1**: Displayed unexpectedly inflated sizes and was **heavily parameter-sensitive**, indicating the need for distinct CRF tuning.

## Notes

* **CRF Mismatch Explanation**: The `libsvtav1` configurations yielded inflated outputs partially due to strict `-crf` boundary incompatibilities with differing FFmpeg preset scales. Fair comparisons ultimately require localized parameter tuning for AV1 to truly scale equivalently against HEVC and VP9 constraints.
* **Future Improvements**: Further development could focus on dynamic bitrate (VBR) capping, 2-pass encoding integration, or extending hardware transcoding features (NVENC/QSV) to offload generational compute cycles.
