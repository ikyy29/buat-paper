import os
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "paper" / "gambar" / "fig1_arsitektur.png"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Lebar tepat 82 mm (1 kolom J-Cosine), tinggi 74 mm (<= 75 mm), semua teks >= 7.0 pt
width_mm = 82.0
height_mm = 74.0
fig_w = width_mm / 25.4
fig_h = height_mm / 25.4

fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=600)
ax.set_xlim(0, width_mm)
ax.set_ylim(0, height_mm)
ax.axis("off")

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]

BLACK = "#111111"
DARK = "#2B2B2B"
GRAY_BORDER = "#555555"
BG_LIGHT = "#F4F4F4"
BG_MED = "#E8E8E8"
BG_WHITE = "#FFFFFF"


def box(x, y, w, h, fc=BG_WHITE, ec=BLACK, lw=0.9, ls="-", r=1.3, zorder=2):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder
    )
    ax.add_patch(p)
    return p


def arrow(x1, y1, x2, y2, ls="-", lw=0.9, color=BLACK, style="-|>", ms=6.5, zorder=4):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle=style, color=color, lw=lw, linestyle=ls,
            mutation_scale=ms, shrinkA=0, shrinkB=0
        ),
        zorder=zorder
    )


# ================= ROW 1: PERAN PENGGUNA =================
roles = [
    (1.2, 25.4, "Pengunjung", "Tanpa dompet"),
    (28.3, 25.4, "Mahasiswa", "MetaMask"),
    (55.4, 25.4, "Admin", "MetaMask"),
]
for rx, rw, title, sub in roles:
    box(rx, 63.2, rw, 9.6, fc=BG_LIGHT, ec=BLACK, lw=0.85, r=1.2)
    ax.text(rx + rw / 2, 69.8, title, ha="center", va="center",
            fontsize=8.0, fontweight="bold", color=BLACK)
    ax.text(rx + rw / 2, 65.8, sub, ha="center", va="center",
            fontsize=7.0, color=DARK)

arrow(13.9, 63.2, 13.9, 59.0)
arrow(41.0, 63.2, 41.0, 59.0)
arrow(68.1, 63.2, 68.1, 59.0)

# ================= ROW 2: FRONTEND DAPP =================
box(1.2, 48.0, 79.6, 10.8, fc=BG_WHITE, ec=BLACK, lw=1.0, r=1.4)
ax.text(41.0, 55.6, "Frontend DApp VoxCampus", ha="center", va="center",
        fontsize=8.2, fontweight="bold", color=BLACK)
ax.text(41.0, 51.0, "Vite • ethers.js v6 • Validasi UTF-8 • textContent",
        ha="center", va="center", fontsize=7.0, color=DARK)

# Arrows Row 2 -> Row 3
arrow(20.4, 48.0, 20.4, 41.5, ls="--", color=DARK)
ax.text(20.4, 44.9, "Baca (gratis)", ha="center", va="center",
        fontsize=7.0, color=DARK, bbox=dict(fc=BG_WHITE, ec="none", pad=0.8), zorder=5)

arrow(61.6, 48.0, 61.6, 41.5, ls="-", color=BLACK)
ax.text(61.6, 44.9, "Tulis (gas)", ha="center", va="center",
        fontsize=7.0, fontweight="bold", color=BLACK, bbox=dict(fc=BG_WHITE, ec="none", pad=0.8), zorder=5)

# ================= ROW 3: JALUR BACA vs JALUR TULIS =================
box(1.2, 24.6, 38.4, 16.6, fc=BG_LIGHT, ec=GRAY_BORDER, lw=0.85, ls="--", r=1.2)
ax.text(20.4, 38.2, "Jalur Baca", ha="center", va="center",
        fontsize=8.0, fontweight="bold", color=BLACK)
ax.text(20.4, 33.0, "RPC Publik / Provider", ha="center", va="center",
        fontsize=7.0, color=DARK)
ax.text(20.4, 28.0, "eth_call (view)", ha="center", va="center",
        fontsize=7.0, style="italic", color=BLACK)

box(42.4, 24.6, 38.4, 16.6, fc=BG_MED, ec=BLACK, lw=0.95, ls="-", r=1.2)
ax.text(61.6, 38.2, "Jalur Tulis", ha="center", va="center",
        fontsize=8.0, fontweight="bold", color=BLACK)
ax.text(61.6, 33.0, "MetaMask Signer", ha="center", va="center",
        fontsize=7.0, color=DARK)
ax.text(61.6, 28.0, "eth_sendTransaction", ha="center", va="center",
        fontsize=7.0, style="italic", color=BLACK)

# Arrows Row 3 -> Row 4
arrow(20.4, 24.6, 20.4, 19.6, ls="--", style="<|-|>", color=DARK)
arrow(48.5, 24.6, 48.5, 19.6, ls="-", style="-|>", color=BLACK)

# ================= ROW 4: SEPOLIA ON-CHAIN + ETHERSCAN =================
box(1.2, 1.2, 56.2, 18.2, fc=BG_LIGHT, ec=BLACK, lw=0.9, ls="--", r=1.3)
ax.text(29.3, 17.0, "Ethereum Sepolia (chainId 11155111)", ha="center", va="center",
        fontsize=7.2, fontweight="bold", color=BLACK)

box(2.6, 2.5, 53.4, 12.2, fc=BG_WHITE, ec=BLACK, lw=1.0, ls="-", r=1.0, zorder=3)
ax.text(29.3, 11.4, "Smart Contract VoxCampus", ha="center", va="center",
        fontsize=7.6, fontweight="bold", color=BLACK, zorder=4)
ax.text(29.3, 6.1, "Isi tetap • hanyaAdmin • Status maju",
        ha="center", va="center", fontsize=7.0, color=DARK, zorder=4)

arrow(57.4, 10.3, 60.8, 10.3, ls=":", color=DARK, ms=6.0)

box(61.0, 1.2, 19.8, 18.2, fc=BG_WHITE, ec=GRAY_BORDER, lw=0.9, ls="-", r=1.2)
ax.text(70.9, 13.4, "Sepolia\nEtherscan", ha="center", va="center",
        fontsize=7.4, fontweight="bold", color=BLACK, linespacing=1.18)
ax.text(70.9, 5.4, "Audit\npublik", ha="center", va="center",
        fontsize=7.0, color=DARK, linespacing=1.15)

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
fig.savefig(OUT_PATH, dpi=600, facecolor="white")
plt.close(fig)
print(f"Saved: {OUT_PATH} ({width_mm:.1f}x{height_mm:.1f} mm, min font = 7.0 pt)")
