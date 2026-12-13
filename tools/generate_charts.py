"""Generate crisp, high-resolution charts, README banner, and OG share card."""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = pathlib.Path("/home/user/workspace/unicorn-factory-lisboa-redesign")
IMG = ROOT / ".github" / "img"
ASSETS = ROOT / "site" / "assets"
IMG.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]
plt.rcParams["axes.edgecolor"] = "#2D3242"
plt.rcParams["axes.linewidth"] = 1.0

BG = "#0A0B0E"
CARD = "#13151B"
TEXT = "#F4F2EC"
MUTED = "#A9AEBD"
PINK = "#FF5C8D"
BLUE = "#6BA1FF"
MINT = "#3EEEAA"
AMBER = "#FFB84D"
GRID = "#252936"

# 1. README Hero Banner (1600x480) & OG Card (1200x630)
def make_banner(out_path, w_px, h_px, subtitle):
    dpi = 100
    fig = plt.figure(figsize=(w_px / dpi, h_px / dpi), dpi=dpi, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Subtle geometric brand shapes on right
    ax.add_patch(FancyBboxPatch((68, 12), 27, 76, boxstyle="round,pad=1.5,rounding_size=3", facecolor=CARD, edgecolor="#2D3242", linewidth=1.5))
    ax.text(81.5, 74, "4-MODEL CONSENSUS", color=MUTED, fontsize=11, fontweight="bold", ha="center")
    ax.text(81.5, 53, "43.3", color=PINK, fontsize=46, fontweight="bold", ha="center", va="center")
    ax.text(81.5, 39, "/ 100  LIVE SITE", color=TEXT, fontsize=12, fontweight="bold", ha="center")
    ax.plot([72, 91], [32, 32], color="#2D3242", lw=1)
    ax.text(81.5, 22, "23 Verified Findings\n7-Page v1.1 Proposal", color=MINT, fontsize=11, fontweight="bold", ha="center", va="center")

    # Left typography
    ax.text(5, 80, "PUBLIC WEB AUDIT  ·  REDESIGN PROPOSAL  ·  v1.1", color=PINK, fontsize=12, fontweight="bold")
    ax.text(5, 57, "Unicorn Factory Lisboa", color=TEXT, fontsize=38, fontweight="bold")
    ax.text(5, 42, subtitle, color=MUTED, fontsize=15)

    # Bottom pills
    pills = [
        (5, "WCAG 2.2 AA", MINT),
        (21, "6/6 SEC HEADERS", BLUE),
        (41, "0 COOKIES", PINK),
        (54, "4-MODEL AUDITED", AMBER),
    ]
    for x, label, col in pills:
        ax.text(x, 18, label, color=col, fontsize=10, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.4", facecolor=CARD, edgecolor=col, linewidth=1.2))

    fig.savefig(out_path, dpi=dpi, facecolor=BG)
    plt.close(fig)

make_banner(IMG / "banner.png", 1600, 460, "5-Pillar Audit of unicornfactorylisboa.com + Live Redesign at factory.paulfleury.com")
make_banner(ASSETS / "og-card.png", 1200, 630, "5-Pillar Public Audit (43.3/100) & Multi-Page Redesign Proposal")

# 2. Chart 1: 4-Model Cross-Audit Grouped Bar Chart
models = ["Gemini 4 Neon\n(Primary)", "Claude Opus 4.8\n(OpenRouter)", "GPT-5.4\n(OpenRouter)", "Grok 4.7\n(OpenRouter)"]
pillars = ["Design", "Compatibility", "Accessibility", "Security", "SEO / GEO"]
scores = {
    "Gemini 4 Neon\n(Primary)": [52, 48, 39, 34, 38],
    "Claude Opus 4.8\n(OpenRouter)": [54, 50, 41, 40, 40],
    "GPT-5.4\n(OpenRouter)": [50, 45, 36, 41, 34],
    "Grok 4.7\n(OpenRouter)": [49, 46, 37, 51, 42],
}
colors = [PINK, BLUE, MINT, AMBER]

fig, ax = plt.subplots(figsize=(12, 5.6), dpi=150, facecolor=BG)
ax.set_facecolor(CARD)
x = np.arange(len(pillars))
width = 0.19
for i, (m, col) in enumerate(zip(models, colors)):
    vals = scores[m]
    bars = ax.bar(x + (i - 1.5) * width, vals, width, label=m.replace("\n", " "), color=col, edgecolor="none", zorder=3)
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f"{int(b.get_height())}",
                ha="center", va="bottom", color=TEXT, fontsize=8.5, fontweight="bold")

ax.axhline(70, color=MINT, linestyle="--", linewidth=1.1, alpha=0.65, zorder=2)
ax.text(4.42, 71.5, "Production Baseline (70)", color=MINT, fontsize=8.5, ha="right", fontweight="bold")

ax.set_ylim(0, 88)
ax.set_xticks(x)
ax.set_xticklabels(pillars, color=TEXT, fontsize=11, fontweight="bold")
ax.tick_params(axis="y", colors=MUTED)
ax.grid(axis="y", color=GRID, linestyle="-", linewidth=0.7, zorder=0)
ax.set_ylabel("Audit Score (0–100)", color=MUTED, fontsize=10, fontweight="bold")
ax.set_title("unicornfactorylisboa.com — 4-Model Cross-Audit Score Calibration (Mean: 43.3 / 100)",
             color=TEXT, fontsize=13, fontweight="bold", pad=16)
leg = ax.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.5, ncol=2)
for t in leg.get_texts():
    t.set_color(TEXT)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
plt.tight_layout()
fig.savefig(IMG / "01_multimodel_matrix.png", dpi=150, facecolor=BG)
plt.close(fig)

# 3. Chart 2: Live Site Mean vs. Redesign Proposal Target (Horizontal Slope / Dumbbell)
fig, ax = plt.subplots(figsize=(11, 5.2), dpi=150, facecolor=BG)
ax.set_facecolor(CARD)
y = np.arange(len(pillars))
live_mean = [51.3, 47.3, 38.3, 41.5, 38.5]
proposal_v11 = [94, 96, 97, 95, 96]

for i in range(len(pillars)):
    ax.plot([live_mean[i], proposal_v11[i]], [y[i], y[i]], color=GRID, linewidth=5, zorder=2)
    ax.scatter(live_mean[i], y[i], color=PINK, s=160, zorder=4, label="Live Site (4-Model Mean)" if i == 0 else "")
    ax.scatter(proposal_v11[i], y[i], color=MINT, s=160, zorder=4, label="factory.paulfleury.com (v1.1 Proposal)" if i == 0 else "")
    ax.text(live_mean[i] - 3.0, y[i], f"{live_mean[i]:.1f}", color=PINK, va="center", ha="right", fontsize=10, fontweight="bold")
    ax.text(proposal_v11[i] + 2.5, y[i], f"{proposal_v11[i]}", color=MINT, va="center", ha="left", fontsize=10, fontweight="bold")
    delta = proposal_v11[i] - live_mean[i]
    ax.text((live_mean[i] + proposal_v11[i]) / 2, y[i] + 0.22, f"+{delta:.1f} pts", color=TEXT, ha="center", fontsize=8.5, fontweight="bold")

ax.set_xlim(20, 108)
ax.set_ylim(-0.7, 4.95)
ax.set_yticks(y)
ax.set_yticklabels(pillars, color=TEXT, fontsize=11, fontweight="bold")
ax.tick_params(axis="x", colors=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.7, zorder=0)
ax.set_xlabel("Quality & Compliance Score (0–100)", color=MUTED, fontsize=10, fontweight="bold")
ax.set_title("Impact of Redesign: Live Site (43.3 Mean) vs. factory.paulfleury.com v1.1 Proposal",
             color=TEXT, fontsize=13, fontweight="bold", pad=28)
leg = ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=2, frameon=True, facecolor=BG, edgecolor=GRID, fontsize=9.5)
for t in leg.get_texts():
    t.set_color(TEXT)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
plt.tight_layout()
fig.savefig(IMG / "02_before_after_delta.png", dpi=150, facecolor=BG)
plt.close(fig)

# 4. Chart 3: Findings Severity Breakdown & Concrete Engineering Metrics
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=150, facecolor=BG)
for a in (ax1, ax2):
    a.set_facecolor(CARD)
    for sp in ["top", "right"]:
        a.spines[sp].set_visible(False)

# Left: Stacked severity by pillar
crit = np.array([1, 1, 3, 1, 2])
high = np.array([3, 2, 0, 3, 2])
med  = np.array([1, 1, 1, 1, 0])
hyg  = np.array([0, 1, 0, 0, 0])
xp = np.arange(len(pillars))
ax1.bar(xp, crit, color=PINK, label="Critical (8)", zorder=3)
ax1.bar(xp, high, bottom=crit, color=AMBER, label="High (10)", zorder=3)
ax1.bar(xp, med, bottom=crit+high, color=BLUE, label="Medium (4)", zorder=3)
ax1.bar(xp, hyg, bottom=crit+high+med, color=MUTED, label="Hygiene (1)", zorder=3)
ax1.set_ylim(0, 6.4)
ax1.set_xticks(xp)
ax1.set_xticklabels(["Design", "Compat.", "A11y", "Security", "SEO/GEO"], color=TEXT, fontsize=9.5, fontweight="bold")
ax1.tick_params(axis="y", colors=MUTED)
ax1.set_ylabel("Verified Findings Count", color=MUTED, fontsize=9.5, fontweight="bold")
ax1.set_title("23 Verified Findings by Pillar & Severity", color=TEXT, fontsize=11.5, fontweight="bold", pad=12)
ax1.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
l1 = ax1.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.2, loc="upper center", ncol=2)
for t in l1.get_texts():
    t.set_color(TEXT)

# Right: Payload & Speed comparison (log-friendly horizontal bars with labels)
metrics = ["Startups HTML (KB)", "Homepage HTML (KB)", "Desktop Load (x100ms)", "Origin Sec Headers"]
live_vals = [1254, 195, 65.5, 0]
prop_vals = [18, 18, 2.5, 6]
ym = np.arange(len(metrics))
h = 0.34
ax2.barh(ym + h/2, live_vals, h, color=PINK, label="Live Site", zorder=3)
ax2.barh(ym - h/2, prop_vals, h, color=MINT, label="v1.1 Proposal", zorder=3)
ax2.set_xscale("symlog", linthresh=10)
ax2.set_xlim(0, 4800)
ax2.set_yticks(ym)
ax2.set_yticklabels(metrics, color=TEXT, fontsize=9.5, fontweight="bold")
ax2.tick_params(axis="x", colors=MUTED)
ax2.set_title("Concrete Engineering Delta (Log Scale)", color=TEXT, fontsize=11.5, fontweight="bold", pad=12)
ax2.grid(axis="x", color=GRID, linewidth=0.7, zorder=0)
for i in range(len(metrics)):
    ax2.text(live_vals[i] * 1.15 + 0.8, ym[i] + h/2, f"{live_vals[i]}", color=PINK, va="center", fontsize=8.5, fontweight="bold")
    ax2.text(prop_vals[i] * 1.15 + 0.8, ym[i] - h/2, f"{prop_vals[i]}", color=MINT, va="center", fontsize=8.5, fontweight="bold")
l2 = ax2.legend(frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.5, loc="lower right")
for t in l2.get_texts():
    t.set_color(TEXT)

plt.tight_layout()
fig.savefig(IMG / "03_severity_and_metrics.png", dpi=150, facecolor=BG)
plt.close(fig)

print("Generated banner, OG card, and 3 high-res charts successfully.")
