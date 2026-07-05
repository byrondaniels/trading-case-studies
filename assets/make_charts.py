"""Generate summary charts for the trading strategy case studies.

Every number here is transcribed from the source research docs in the
weekend-trend-trader repo. No data is fabricated or interpolated. See the
case-study markdown for the file each table is drawn from.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "-",
        "figure.dpi": 130,
    }
)

INK = "#1a1a2e"
GOOD = "#2a9d8f"
BAD = "#e76f51"
NEUTRAL = "#8d99ae"
ACCENT = "#264653"


def savefig(fig, name):
    fig.tight_layout()
    fig.savefig(f"assets/{name}", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------------------
# Chart 1: The walk-forward "truth serum".
# Source: docs/strategies/rs_extension_can.md (walk-forward table) and
# docs/strategies/rs_extension_can_wave3_experiments.md (chandelier walk-forward).
# MAR ratio by half, for three variants.
# ---------------------------------------------------------------------------
def chart_walk_forward():
    variants = ["Baseline\n(no quality filter)", "C15 quality filter\n(shipped)", "Chandelier exit\n(rejected)"]
    train_mar = [1.38, 1.52, 1.34]
    validate_mar = [0.53, 1.33, 1.32]
    colors_train = [NEUTRAL, GOOD, BAD]

    x = range(len(variants))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8.5, 5))
    b1 = ax.bar([i - width / 2 for i in x], train_mar, width, label="Train (2016-2020)", color=colors_train, alpha=0.55)
    b2 = ax.bar([i + width / 2 for i in x], validate_mar, width, label="Validate (2021-2026)", color=colors_train)

    for bars in (b1, b2):
        for bar in bars:
            ax.annotate(
                f"{bar.get_height():.2f}",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                ha="center", va="bottom", fontsize=9, color=INK,
            )

    ax.set_xticks(list(x))
    ax.set_xticklabels(variants)
    ax.set_ylabel("MAR ratio (CAGR / max drawdown)")
    ax.set_title("Walk-forward validation: the quality filter holds, the exit tweak collapses", fontsize=12, fontweight="bold", color=INK)
    ax.axhline(1.0, color=INK, lw=0.8, ls=":", alpha=0.5)
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylim(0, 1.75)
    # Faint annotation explaining the read, placed under the axis.
    ax.text(
        0.0, -0.22,
        "Light bar = first half (train)    Solid bar = second half (validate)    Dotted line = MAR 1.0",
        transform=ax.transAxes, fontsize=8.5, color=NEUTRAL,
    )
    savefig(fig, "walk_forward_mar.png")


# ---------------------------------------------------------------------------
# Chart 2: The full-window trap.
# Source: docs/strategies/rs_extension_can_wave3_experiments.md full results table.
# Full-window MAR ranking vs walk-forward verdict for the top wave-3 variants.
# ---------------------------------------------------------------------------
def chart_full_window_trap():
    labels = ["Chandelier\nexit", "Breadth\nfilter", "C15 baseline\n(incumbent)", "Ext-tighten\nexit", "ROC/vol\nranking"]
    full_mar = [1.23, 1.14, 1.09, 1.02, 0.67]
    # green = passed walk-forward / shipped; red = failed; grey = incumbent
    bar_colors = [BAD, NEUTRAL, GOOD, NEUTRAL, BAD]

    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(labels, full_mar, color=bar_colors)
    for bar in bars:
        ax.annotate(
            f"{bar.get_height():.2f}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            ha="center", va="bottom", fontsize=9, color=INK,
        )
    ax.set_ylabel("Full-window MAR (2016-2026)")
    ax.set_title("Ranking on the full window promotes the wrong strategy", fontsize=12, fontweight="bold", color=INK)
    ax.set_ylim(0, 1.45)
    # Arrow calling out that the top-ranked variant is the rejected one.
    ax.annotate(
        "Ranks #1 on the full window\nbut fails walk-forward",
        xy=(0, 1.23), xytext=(1.15, 1.35),
        fontsize=9, color=BAD,
        arrowprops=dict(arrowstyle="->", color=BAD, lw=1.3),
    )
    savefig(fig, "full_window_trap.png")


# ---------------------------------------------------------------------------
# Chart 3: The 52-week-high quality filter tuning curve.
# Source: docs/strategies/rs_extension_can.md quality-filter tuning table.
# Shows that MAR peaks at the 15% threshold that was selected -- and that
# a nearby threshold with higher CAGR carried much worse drawdown.
# ---------------------------------------------------------------------------
def chart_quality_filter_curve():
    configs = ["none", "30%", "25%", "20%", "15%\n(chosen)"]
    cagr = [24.8, 26.7, 27.9, 28.7, 25.8]
    max_dd = [36.2, 33.7, 26.7, 30.5, 23.7]
    mar = [0.68, 0.79, 1.04, 0.94, 1.09]

    fig, ax1 = plt.subplots(figsize=(8.5, 5))
    ax2 = ax1.twinx()

    x = range(len(configs))
    l1 = ax1.plot(x, cagr, "-o", color=GOOD, label="CAGR %")
    l2 = ax1.plot(x, max_dd, "-o", color=BAD, label="Max drawdown %")
    l3 = ax2.plot(x, mar, "-s", color=ACCENT, label="MAR (right axis)", lw=2.4)

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(configs)
    ax1.set_xlabel("52-week-high proximity filter (reject if farther than X below high)")
    ax1.set_ylabel("CAGR / Max drawdown (%)")
    ax2.set_ylabel("MAR ratio")
    ax2.spines["top"].set_visible(False)
    ax1.set_title("Choosing the filter on best risk-adjusted return, not best raw return", fontsize=12, fontweight="bold", color=INK)

    lines = l1 + l2 + l3
    ax1.legend(lines, [ln.get_label() for ln in lines], frameon=False, loc="center right")
    ax2.set_ylim(0.5, 1.2)
    # Mark the chosen point.
    ax2.annotate("best MAR", xy=(4, 1.09), xytext=(3.0, 1.13),
                 fontsize=9, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT))
    savefig(fig, "quality_filter_curve.png")


# ---------------------------------------------------------------------------
# Chart 4 (case study 2): ETF rotation -- headline vs long-history reality.
# Source: docs/strategies/etf_rotation_can.md (final results table + extended
# history evaluation section).
# ---------------------------------------------------------------------------
def chart_etf_reality_check():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(10, 4.6))

    # Left: CAGR edge over benchmark, headline vs 22-year.
    axL.bar(["10-yr headline\n(2016-2026)", "22-yr eval\n(2004-2026)", "True OOS\n(2004-2015)"],
            [14.6, 12.3, 8.7], color=[NEUTRAL, ACCENT, ACCENT], label="Strategy CAGR %")
    axL.bar(["10-yr headline\n(2016-2026)", "22-yr eval\n(2004-2026)", "True OOS\n(2004-2015)"],
            [12.8, 9.7, 6.8], color=NEUTRAL, alpha=0.4, width=0.5, label="XIU buy & hold %")
    axL.set_ylabel("CAGR (%)")
    axL.set_title("Return shrinks with longer history", fontsize=11, fontweight="bold", color=INK)
    axL.legend(frameon=False, fontsize=8.5)
    for i, v in enumerate([14.6, 12.3, 8.7]):
        axL.text(i, v + 0.3, f"{v:.1f}", ha="center", fontsize=8.5, color=INK)

    # Right: max drawdown, headline vs 2008-inclusive.
    axR.bar(["10-yr headline\ndrawdown", "22-yr eval\ndrawdown", "XIU B&H\n(2004-2026)"],
            [25.2, 32.6, 47.9], color=[NEUTRAL, BAD, NEUTRAL])
    axR.set_ylabel("Max drawdown (%)")
    axR.set_title("Drawdown estimate revised 25% → 33%", fontsize=11, fontweight="bold", color=INK)
    for i, v in enumerate([25.2, 32.6, 47.9]):
        axR.text(i, v + 0.5, f"{v:.1f}", ha="center", fontsize=8.5, color=INK)
    axR.set_ylim(0, 55)

    fig.suptitle("ETF rotation: what the extra 12 years of history changed", fontsize=12.5, fontweight="bold", color=INK)
    savefig(fig, "etf_reality_check.png")


# ---------------------------------------------------------------------------
# Chart 5 (case study 2): bootstrap edge distribution (schematic).
# Source: docs/strategies/etf_rotation_can.md -- block bootstrap, 269 monthly
# excess returns, block=6: annualized edge +2.4%, 95% CI [-0.8%, +6.5%],
# P(no edge) ~ 6%.
# We draw the reported point estimate and CI as an interval plot; we do NOT
# fabricate a full distribution beyond the reported summary statistics.
# ---------------------------------------------------------------------------
def chart_bootstrap_ci():
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    point = 2.4
    lo, hi = -0.8, 6.5
    ax.errorbar([point], [0], xerr=[[point - lo], [hi - point]], fmt="o",
                color=ACCENT, capsize=6, markersize=9, lw=2.2)
    ax.axvline(0, color=BAD, ls="--", lw=1.4)
    ax.text(0, 0.35, "no edge", color=BAD, ha="center", fontsize=9)
    ax.annotate(f"point estimate +{point:.1f}%/yr", (point, 0), (point, 0.28),
                ha="center", fontsize=9, color=ACCENT)
    ax.annotate(f"{lo:.1f}%", (lo, 0), (lo, -0.35), ha="center", fontsize=8.5, color=NEUTRAL)
    ax.annotate(f"+{hi:.1f}%", (hi, 0), (hi, -0.35), ha="center", fontsize=8.5, color=NEUTRAL)
    ax.set_yticks([])
    ax.set_xlabel("Annualized excess return vs XIU (%)  —  95% block-bootstrap CI")
    ax.set_title("Edge is probably real, not a slam dunk (P(no edge) ≈ 6%)", fontsize=12, fontweight="bold", color=INK)
    ax.set_ylim(-0.6, 0.6)
    ax.set_xlim(-4, 8)
    ax.spines["left"].set_visible(False)
    savefig(fig, "etf_bootstrap_ci.png")


if __name__ == "__main__":
    chart_walk_forward()
    chart_full_window_trap()
    chart_quality_filter_curve()
    chart_etf_reality_check()
    chart_bootstrap_ci()
    print("all charts written")
