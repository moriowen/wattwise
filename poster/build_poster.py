"""Build the one-page WattWise poster from the repository's exported results."""

import json
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
URL = "https://wattwise-taupe-seven.vercel.app"
WIDTH, HEIGHT = 30, 40
PAPER = "#FFFFFF"
INK = "#202124"
MUTED = "#5F6368"
GRID = "#E8EAED"
YELLOW = "#FBBC04"
GOLD = "#F9AB00"
WINDOW = "#FEF7E0"
SLATE = "#9AA0A6"
BLUE = "#1A73E8"
GREEN = "#34A853"
PURPLE = "#9334E6"
PANEL = "#FEF7E0"

ROUTINES = {
    0: ("Mid-morning", "#4285F4"),
    1: ("Late evening", PURPLE),
    2: ("Steady / daytime", GREEN),
    3: ("Early evening", GOLD),
    4: ("Sharp morning", "#EA4335"),
}

mpl.rcParams.update({
    "font.family": "DejaVu Sans",
    "pdf.fonttype": 42,
    "axes.facecolor": PAPER,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
})

fig = plt.figure(figsize=(WIDTH, HEIGHT), facecolor=PAPER)


def text(x, y, value, size=24, *, color=INK, weight="normal", **kwargs):
    return fig.text(x / WIDTH, 1 - y / HEIGHT, value, fontsize=size, color=color,
                    weight=weight, va="top", linespacing=1.33, **kwargs)


def block(x, y, w, h, color):
    fig.add_artist(Rectangle((x / WIDTH, 1 - (y + h) / HEIGHT), w / WIDTH,
                             h / HEIGHT, transform=fig.transFigure,
                             facecolor=color, edgecolor="none", zorder=0))


def rule(y):
    block(1.05, y, 27.9, 0.023, GRID)


def axis(x, y, w, h):
    ax = fig.add_axes([x / WIDTH, 1 - (y + h) / HEIGHT, w / WIDTH, h / HEIGHT])
    ax.tick_params(axis="both", labelsize=21, length=0, pad=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_axisbelow(True)
    return ax


def legend(x, y, marker, label, color, size=22):
    text(x, y, marker, size, color=color)
    text(x + 0.55, y, label, size, color=INK)


def heading(x, y, value):
    text(x, y, value, 36, weight="bold")


def header():
    block(1.10, 0.75, 0.22, 1.55, YELLOW)
    text(1.62, 0.62, "WattWise", 70, weight="bold")
    text(1.62, 1.90, "Which household routines shape the evening electricity peak?", 31, color=MUTED)
    text(1.10, 2.95, "Team 024 · CSE 6242 · Explore the data at wattwise-taupe-seven.vercel.app",
         21, url=URL)
    text(28.90, 0.75,
         "Atharva Mohite · Ishan Nitin Jawale\n"
         "Purav Ahya · Rithvik Mattipalli\n"
         "Videh Aggarwal · Yash Jignesh Desai", 22, ha="right")
    block(1.05, 3.75, 27.9, 0.06, YELLOW)


def introduction():
    heading(1.10, 4.25, "Motivation")
    text(1.10, 5.05,
         "Power grids need enough capacity for the hours when many homes\n"
         "draw electricity at once. We looked across the full day to see which\n"
         "household routines drive demand and whether the answer depends\n"
         "on how we analyse the data. Usage rose in the evening, so we used\n"
         "5–8 pm as a reference window and compared it with the busiest\n"
         "5% of hours across the day.", 25)
    text(1.10, 8.55,
         "Network planners and suppliers can see where tariffs or demand response could help.\n"
         "Energy researchers can check which findings hold across analysis choices.\n"
         "Policymakers can see where to target energy efficiency programmes.", 22, color=MUTED)

    heading(15.37, 4.25, "Research questions and findings")
    qa = [
        ("Q1", "Which routines drive the peak?",
         "Steady days supply the most. Early-evening days concentrate more use at peak."),
        ("Q2", "Does the result hold if we change how we define the peak?",
         "Yes. Early-evening days still make up more of peak use than of all-day use."),
        ("Q3", "Which method keeps peak times distinct?",
         "k-means keeps morning and evening peaks apart. k-Shape can group them."),
        ("Q4", "How long do fitting and chart updates take?",
         "Fitting takes a few seconds. Picking a saved run updates the charts in 20 ms."),
        ("Q5", "How much more do homes use on evening-peaking days?",
         "In 34 homes, 5–8 pm use roughly doubled on evening-peaking days."),
        ("Q6", "How much of the peak could rooftop solar cover?",
         "A battery brings solar coverage to nearly half overall and about a sixth in winter."),
    ]
    for i, (q, ask, answer) in enumerate(qa):
        y = 5.05 + i * 0.93
        text(15.37, y, q, 22, weight="bold")
        text(16.30, y, ask, 22, weight="bold")
        text(16.30, y + 0.42, answer, 21, color=MUTED)
    rule(10.75)


def approach():
    heading(1.10, 11.10, "Data")
    text(1.10, 11.90,
         "IDEAL followed 255 homes near Edinburgh\n"
         "from 2016 to 2018 (Edinburgh DataShare).\n"
         "We turned 15.7 GB of second-by-second\n"
         "meter readings into 1.53 million hourly rows.\n"
         "We kept 33,905 days from 252 homes,\n"
         "each with at least 80% hourly coverage.\n"
         "We excluded clock-change days and days\n"
         "affected by the 17 April 2018 meter fault.", 24)

    heading(10.55, 11.10, "Approach")
    text(10.55, 11.90,
         "A home can follow different routines on\n"
         "different days. We group days into five routines\n"
         "using 24 hourly shares of use (k-means).\n"
         "We divide each routine’s peak share by its\n"
         "all-day share. We repeat this for 72 settings\n"
         "and use the Hungarian algorithm to match\n"
         "each run’s groups to the reference routines.", 24)

    heading(20.00, 11.10, "Interactive tool")
    text(20.00, 11.90,
         "The D3 site links the charts on one page.\n"
         "•  Compare routines and peak shares (Q1).\n"
         "•  Select one of 72 runs to compare it with\n"
         "    the reference charts (Q2–Q4).\n"
         "•  Inspect appliance use minute by minute\n"
         "    in individual homes (Q5).\n"
         "•  Compare solar and battery scenarios\n"
         "    for each home (Q6).", 24)
    rule(15.76)


def routine_profiles(profiles):
    heading(1.10, 16.16, "Five patterns of daily electricity use")
    text(1.10, 16.91, "Lines show the average hourly share of daily use. Bands cover the middle half of days. Shading marks 5–8 pm local time.", 23, color=MUTED)

    hours = np.arange(24) + 0.5
    cols = [f"p{hour:02}" for hour in range(24)]
    captions = [
        "7–8 am accounts for 25% of use.",
        "Use stays high from 8 to 11 am.",
        "Use is spread across the day.",
        "About a third of use falls in 5–8 pm.",
        "Use peaks at 8 pm, after the window.",
    ]
    for col, cluster in enumerate([4, 0, 2, 3, 1]):
        name, color = ROUTINES[cluster]
        rows = profiles.loc[profiles.cluster == cluster, cols]
        x = 1.45 + col * 5.57
        text(x, 17.78, name, 24, color=color, weight="bold")
        ax = axis(x, 18.37, 5.04, 2.77)
        ax.axvspan(17, 20, color=WINDOW)
        ax.fill_between(hours, rows.quantile(0.25), rows.quantile(0.75),
                        color=color, alpha=0.17, linewidth=0)
        ax.plot(hours, rows.mean(), color=color, linewidth=3)
        ax.set(xlim=(0, 24), ylim=(0, 0.30), xticks=[0, 6, 12, 18, 24],
               yticks=[0, 0.1, 0.2, 0.3])
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        if col:
            ax.tick_params(labelleft=False)
        text(x, 21.65, captions[col], 18)
    rule(22.19)


def peak_contribution(peak):
    heading(1.10, 22.72, "Q1  Peak contribution")
    text(1.10, 23.47, "Each routine’s share of all-day and peak use in the reference run", 22, color=MUTED)
    legend(1.10, 23.99, "■", "All day", SLATE)
    legend(5.06, 23.99, "■", "5–8 pm", GOLD)
    ordered = peak.loc[[3, 2, 1, 0, 4]]
    ax = axis(5.70, 24.67, 8.39, 4.30)
    y = np.arange(len(ordered))
    ax.barh(y - 0.17, ordered.use_share, height=0.29, color=SLATE)
    ax.barh(y + 0.17, ordered.peak_share, height=0.29, color=GOLD)
    ax.set(yticks=y, yticklabels=[ROUTINES[i][0] for i in ordered.index],
           xlim=(0, 0.51), xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for i in range(2):
        for offset, key in [(-0.17, "use_share"), (0.17, "peak_share")]:
            value = ordered.iloc[i][key]
            ax.text(value + 0.009, i + offset, f"{value:.0%}", va="center", fontsize=19)
    text(1.10, 30.19,
         "Steady days supply the most peak electricity in the reference run (35%).\n"
         "Early-evening days account for 34% of peak use and 21% of all-day use.", 22)


def robustness(early):
    heading(15.37, 22.72, "Q2–Q3  Comparing runs")
    text(15.37, 23.47, "Each dot is a run. The dashed line marks equal peak and all-day shares.", 22, color=MUTED)
    legend(15.37, 23.99, "●", "k-means", GOLD)
    legend(19.87, 23.99, "○", "k-Shape", PURPLE)

    ordered = early.sort_values("leverage").reset_index(drop=True)
    ax = axis(16.47, 24.67, 12.38, 4.30)
    mask = ordered.algorithm == "kmeans"
    ax.scatter(ordered.index[mask] + 1, ordered.loc[mask, "leverage"], s=80,
               color=GOLD, edgecolors=INK, linewidths=0.6, zorder=3)
    ax.scatter(ordered.index[~mask] + 1, ordered.loc[~mask, "leverage"], s=72,
               facecolors=PAPER, edgecolors=PURPLE, linewidths=2.0, zorder=3)
    ax.axhline(1, color=MUTED, linestyle="--", linewidth=1.6)
    ax.set(xlim=(0, 73), ylim=(0.93, 1.69), xticks=[1, 24, 48, 72],
           yticks=[1, 1.2, 1.4, 1.6], yticklabels=["×1.0", "×1.2", "×1.4", "×1.6"])
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    text(22.72, 29.61, "Runs sorted by peak concentration", 20, color=MUTED, ha="center")
    text(15.37, 30.19,
         "Early evening’s peak share exceeds its all-day share\n"
         "in 71 of 72 runs. The ratio varies more with the\n"
         "clustering method than with the choice of peak hours.", 22)
    text(25.04, 30.19, "1.48 to 1.65", 22, weight="bold")
    text(25.04, 30.64, "95% interval from\nresampling homes", 18, color=MUTED)


def applications(solar):
    rule(32.04)
    heading(15.37, 32.55, "Q6  Solar and storage")
    text(15.37, 33.26, "Estimated solar coverage of 5–8 pm use on early-evening days", 23)
    legend(15.37, 33.85, "■", "3 kWp panels", YELLOW, 21)
    legend(20.42, 33.85, "■", "Panels + 5 kWh battery", GREEN, 21)
    values = solar.pivot(index="season", columns="battery_kwh", values="solar_share_of_peak")
    ax = axis(16.27, 34.66, 12.06, 2.93)
    for offset, battery, color in [(-0.19, 0, YELLOW), (0.19, 5, GREEN)]:
        heights = values.loc[["all", "winter"], battery]
        bars = ax.bar(np.arange(2) + offset, heights, width=0.31, color=color)
        ax.bar_label(bars, labels=[f"{value:.0%}" for value in heights], padding=5, fontsize=20)
    ax.set(xlim=(-0.6, 1.6), ylim=(0, 0.57), xticks=[0, 1],
           xticklabels=["All retained days", "Winter"], yticks=[0, 0.25, 0.5])
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    text(15.37, 38.18,
         "A battery raises solar coverage from 14% to 47% overall. In winter it reaches 16%.",
         21)
    text(15.37, 38.64, "We calibrated PVGIS estimates using Sheffield Solar PV_Live.", 19, color=MUTED)

    appliance_example()
    rule(39.46)


def appliance_example():
    dishwasher_blue = "#4C78A8"
    heading(1.10, 32.55, "Q5  Inside one evening peak")
    text(1.10, 33.26, "IDEAL home 65 · 16 March 2018 · 5-minute averages (local time)", 22)
    legend(1.10, 33.85, "━", "Whole home", INK, 21)
    legend(6.11, 33.85, "■", "Dishwasher", dishwasher_blue, 21)
    legend(10.85, 33.85, "■", "All other use", GREEN, 21)

    day = pd.Timestamp("2018-03-16")
    with (ROOT / "viz2/data/home65/2018-03.json").open() as f:
        month = json.load(f)
    start = int((day - pd.Timestamp(month["start"])).total_seconds() / 60)
    first, last = start + 16 * 60, start + 21 * 60
    frame = pd.DataFrame({
        "mains": month["mains"][first:last],
        "dishwasher": month["series"]["dishwasher"][first:last],
    }, dtype=float)
    frame["dishwasher"] = frame["dishwasher"].fillna(0).where(frame["mains"].notna())
    kw = frame.groupby(frame.index // 5).mean() / 1000
    edges = np.linspace(16, 21, len(kw) + 1)

    ax = axis(2.39, 34.66, 12.16, 2.93)
    ax.axvspan(17, 20, color=WINDOW)
    other_kw = kw["mains"] - kw["dishwasher"]
    ax.stairs(other_kw, edges, fill=True, color="#A8DAB5", linewidth=0)
    ax.stairs(kw["mains"], edges, baseline=other_kw, fill=True, color=dishwasher_blue, linewidth=0)
    ax.stairs(kw["mains"], edges, baseline=None, color=INK, linewidth=2)
    ax.set(xlim=(16, 21), xticks=np.arange(16, 22),
           xticklabels=[f"{hour}:00" for hour in range(16, 22)])
    ax.set_ylabel("kW", fontsize=20, rotation=0, labelpad=25)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    peak = frame.iloc[60:240].sum() / 60_000
    text(1.10, 38.18,
         "The dishwasher used about a quarter of this home’s 5–8 pm electricity.",
         21)
    text(1.10, 38.64,
         f"It used {peak.dishwasher:.2f} kWh out of {peak.mains:.2f} kWh in those three hours.",
         19, color=MUTED)


def main():
    profiles = pd.read_csv(ROOT / "wattwise/clustering/data/homeday_profiles_clustered.csv")
    peak = pd.read_csv(ROOT / "wattwise/clustering/data/cluster_peak_summary.csv", index_col="cluster")
    routines = pd.read_csv(ROOT / "multiverse/output/routines.csv")
    early = routines.loc[routines.routine == "Early-evening"]
    solar = pd.read_csv(ROOT / "solar/output/summary.csv").query(
        "direction == 'south' and calibrated and kwp == 3 and routine == 'Early-evening'"
    )
    header()
    introduction()
    approach()
    routine_profiles(profiles)
    peak_contribution(peak)
    robustness(early)
    applications(solar)
    fig.savefig(HERE / "team024poster.pdf", metadata={
        "Title": "WattWise | Which household routines shape the evening electricity peak?",
        "Author": "CSE 6242 Team 024",
    })


if __name__ == "__main__":
    main()
