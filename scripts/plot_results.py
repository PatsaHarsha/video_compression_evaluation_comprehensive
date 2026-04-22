import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

# Windows Unicode output fix for emojis
sys.stdout.reconfigure(encoding='utf-8')

CSV_FILE = "../results/evaluation_results.csv"

# =========================
# LOAD DATA
# =========================
if not os.path.exists(CSV_FILE):
    print(f"❌ CSV file not found: {CSV_FILE}")
    exit()

df = pd.read_csv(CSV_FILE)

required_cols = ["encoder", "size_MB", "psnr", "ssim"]
for col in required_cols:
    if col not in df.columns:
        print(f"❌ Missing column: {col}")
        exit()

# =========================
# CLEAN DATA
# =========================
df = df.dropna(subset=required_cols)

# =========================
# SUMMARY STATS
# =========================
summary = df.groupby("encoder").mean(numeric_only=True)

print("\n📊 Summary Statistics:\n")
print(summary)

# =========================
# PLOT 1: Size vs PSNR
# =========================
plt.figure(figsize=(10, 6))

encoders = df["encoder"].unique()
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
for i, enc in enumerate(encoders):
    subset = df[df["encoder"] == enc]
    plt.scatter(subset["size_MB"], subset["psnr"], label=enc, s=100, color=colors[i % len(colors)], alpha=0.8)

plt.xlabel("File Size (MB)")
plt.ylabel("PSNR (dB)")
plt.title("Size vs PSNR Trade-off")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.7)
plt.tight_layout()
plt.savefig("../results/size_vs_psnr.png", dpi=300)
plt.close()

# =========================
# PLOT 2: SSIM Comparison
# =========================
plt.figure(figsize=(10, 6))

summary["ssim"].plot(kind="bar", color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'][:len(summary)], edgecolor='black')

plt.xlabel("Encoder")
plt.ylabel("Average SSIM")
plt.xticks(rotation=0)
plt.title("Perceptual Quality (SSIM) Comparison Across Encoders")
plt.grid(True, linestyle="--", alpha=0.7, axis='y')
plt.tight_layout()
plt.savefig("../results/ssim_comparison.png", dpi=300)
plt.close()

# =========================
# PLOT 3: Size Comparison
# =========================
plt.figure(figsize=(10, 6))

summary["size_MB"].plot(kind="bar", color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'][:len(summary)], edgecolor='black')

plt.xlabel("Encoder")
plt.ylabel("Average File Size (MB)")
plt.xticks(rotation=0)
plt.title("Compression Efficiency (Size) Comparison Across Encoders")
plt.grid(True, linestyle="--", alpha=0.7, axis='y')
plt.tight_layout()
plt.savefig("../results/size_comparison.png", dpi=300)
plt.close()

# =========================
# BEST RESULTS
# =========================
best_quality_psnr = summary["psnr"].idxmax()
best_quality_ssim = summary["ssim"].idxmax()
best_compression = summary["size_MB"].idxmin()

print("\n🏆 Best Results:")
print(f"Best PSNR: {best_quality_psnr}")
print(f"Best SSIM: {best_quality_ssim}")
print(f"Best Compression (smallest size): {best_compression}")

print("\n✅ Graphs generated successfully!")