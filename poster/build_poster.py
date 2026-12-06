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
PAPER = "#FAF8F2"
INK = "#182F35"
MUTED = "#4A6367"
GRID = "#DADFD6"
OCHRE = "#A75E09"
CREAM = "#F4E8D2"
WHITE = "#FFFFFF"

ROUTINES = {
    0: ("Mid-morning", "#247598"),
    1: ("Late evening", "#75549C"),
    2: ("Steady / daytime", "#277B67"),
    3: ("Early evening", "#C47A16"),
    4: ("Sharp morning", "#A64575"),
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


def heading(x, y, value):
    text(x, y, value, 36, weight="bold")


def header():
    block(0, 0, 30, 5.48, INK)
    text(1.10, 0.75, "CSE 6242  /  GEORGIA TECH  /  TEAM 024", 22, color="#B5D3D0", weight="bold")
    text(1.05, 1.24, "WattWise", 80, color=WHITE, weight="bold")
    text(1.10, 2.67, "Which household routines shape the evening surge?", 41, color=WHITE)
    text(1.10, 3.83,
         "Atharva Mohite  ·  Ishan Nitin Jawale  ·  Purav Ahya\n"
         "Rithvik Mattipalli  ·  Videh Aggarwal  ·  Yash Jignesh Desai",
         23, color="#DCEBE7")
    text(28.90, 4.13, "Interactive demo", 22, color=WHITE, ha="right", weight="bold", url=URL)
    text(28.90, 4.60, "wattwise-taupe-seven.vercel.app", 19, color="#DCEBE7", ha="right", url=URL)


def introduction():
    heading(1.10, 6.09, "Motivation")
    text(1.10, 6.84,
         "When many households draw power at once, local\n"
         "networks need enough capacity to serve them.\n"
         "WattWise shows which daily routines overlap in\n"
         "the 5–8 pm study window and asks whether that\n"
         "pattern holds when the analysis changes.", 25)
    block(15.10, 6.04, 13.85, 3.49, CREAM)
    text(15.60, 6.39, "EARLY-EVENING ROUTINE", 22, color=OCHRE, weight="bold")
    text(15.53, 6.89, "21% to 34%", 58, color=INK, weight="bold")
    text(15.64, 8.09, "Share of all-day use compared with share of 5–8 pm use", 23)
    text(15.64, 8.62, "Peak concentration is above ×1 in 71 of 72 analyses.", 23, weight="bold")
    rule(10.04)


def approach():
    heading(1.10, 10.54, "Data")
    text(1.10, 11.25,
         "IDEAL Household Energy Dataset\n"
         "Downloaded from Edinburgh DataShare.\n"
         "255 study homes near Edinburgh, 2016–18.", 23)
    text(1.10, 12.83,
         "15.7 GB of 1-second mains readings from\n"
         "254 homes yielded 1.53 million hourly rows.\n"
         "Keeping complete days with at least 80%\n"
         "coverage in each hour left 33,905 home-days\n"
         "from 252 homes.", 23)
    heading(11.22, 10.54, "Approach")
    text(11.22, 11.25, "Hourly energy   →   Daily profiles   →   Five routines", 28, weight="bold")
    text(11.22, 12.07,
         "A home-day is one home on one date. K-means groups the 24 hourly\n"
         "shares of a day's energy, so high- and low-use days with similar timing\n"
         "can group together. We then use actual kWh to measure peak contribution.", 24)
    text(11.22, 13.75,
         "The interactive view links all 72 runs to the reference charts. We match\n"
         "groups by their hourly profiles so readers can see whether the same\n"
         "routine persists when the settings or number of groups change.", 24)
    rule(15.76)


def routine_profiles(profiles):
    heading(1.10, 16.16, "Five routines describe when households use electricity")
    text(1.10, 16.91, "Average hourly share of daily electricity. Bands show the middle 50% of days. Gold shading marks 5–8 pm local time.", 23, color=MUTED)

    hours = np.arange(24) + 0.5
    cols = [f"p{hour:02}" for hour in range(24)]
    for col, cluster in enumerate([4, 0, 2, 3, 1]):
        name, color = ROUTINES[cluster]
        rows = profiles.loc[profiles.cluster == cluster, cols]
        x = 1.45 + col * 5.57
        text(x, 17.78, name, 24, color=color, weight="bold")
        ax = axis(x, 18.37, 5.04, 2.77)
        ax.axvspan(17, 20, color=CREAM)
        ax.fill_between(hours, rows.quantile(0.25), rows.quantile(0.75),
                        color=color, alpha=0.17, linewidth=0)
        ax.plot(hours, rows.mean(), color=color, linewidth=3)
        ax.set(xlim=(0, 24), ylim=(0, 0.23), xticks=[0, 6, 12, 18, 24],
               yticks=[0, 0.1, 0.2])
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        if col:
            ax.tick_params(labelleft=False)
    rule(22.19)


def peak_contribution(peak):
    heading(1.10, 22.72, "Peak contribution")
    text(1.10, 23.47, "Share of each period's electricity in the reference run", 22, color=MUTED)
    text(1.10, 23.99, "■  All day", 22, color="#576C6E")
    text(5.06, 23.99, "■  5–8 pm", 22, color=OCHRE)
    ordered = peak.loc[[3, 2, 1, 0, 4]]
    ax = axis(5.70, 24.67, 8.39, 4.30)
    y = np.arange(len(ordered))
    ax.barh(y - 0.17, ordered.use_share, height=0.29, color="#7F9292")
    ax.barh(y + 0.17, ordered.peak_share, height=0.29, color="#C47A16")
    ax.set(yticks=y, yticklabels=[ROUTINES[i][0] for i in ordered.index],
           xlim=(0, 0.51), xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for i in range(2):
        for offset, key in [(-0.17, "use_share"), (0.17, "peak_share")]:
            value = ordered.iloc[i][key]
            ax.text(value + 0.009, i + offset, f"{value:.0%}", va="center", fontsize=19)
    text(1.10, 29.85,
         "Peak concentration = 5–8 pm share ÷ all-day share.\n"
         "Early evening has the highest ratio (×1.61). Steady\n"
         "days contribute the most 5–8 pm energy (35%) in\n"
         "this run and rank first in 30 of 72 runs overall.", 23)


def robustness(early):
    heading(15.37, 22.72, "Experiments and results")
    text(15.37, 23.47, "Early-evening peak concentration across 72 runs", 22, color=MUTED)
    text(15.37, 23.99, "●  k-means", 22, color=OCHRE)
    text(19.87, 23.99, "○  k-Shape", 22, color=OCHRE)

    ordered = early.sort_values("leverage").reset_index(drop=True)
    ax = axis(16.47, 24.67, 12.38, 4.30)
    mask = ordered.algorithm == "kmeans"
    ax.scatter(ordered.index[mask] + 1, ordered.loc[mask, "leverage"], s=72,
               color="#C47A16", zorder=3)
    ax.scatter(ordered.index[~mask] + 1, ordered.loc[~mask, "leverage"], s=72,
               facecolors=PAPER, edgecolors="#A75E09", linewidths=2.0, zorder=3)
    ax.axhline(1, color=MUTED, linestyle="--", linewidth=1.6)
    ax.set(xlim=(0, 73), ylim=(0.93, 1.69), xticks=[1, 24, 48, 72],
           yticks=[1, 1.2, 1.4, 1.6], yticklabels=["×1.0", "×1.2", "×1.4", "×1.6"])
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    text(22.72, 29.61, "Runs sorted by peak concentration", 20, color=MUTED, ha="center")
    text(15.37, 30.22,
         "The 72 runs vary coverage, group count, algorithm, days\n"
         "and peak definition. The early-evening median is ×1.59\n"
         "with k-means and ×1.13 with k-Shape, which can align\n"
         "days that peak at different clock times.", 23)
    text(15.37, 32.07, "95% home-level bootstrap interval for the ratio: ×1.48–1.65", 20, color=MUTED)


def applications(solar):
    rule(32.64)
    heading(1.10, 33.10, "Solar and storage")
    text(1.10, 33.84, "Modelled share of early-evening 5–8 pm use covered by solar", 23)
    text(1.10, 34.42, "■  3 kWp panels", 21, color="#52716B")
    text(6.15, 34.42, "■  Panels + 5 kWh battery", 21, color=OCHRE)
    values = solar.pivot(index="season", columns="battery_kwh", values="solar_share_of_peak")
    ax = axis(2.00, 35.17, 12.06, 2.42)
    for offset, battery, color in [(-0.19, 0, "#719083"), (0.19, 5, "#C47A16")]:
        heights = values.loc[["all", "winter"], battery]
        bars = ax.bar(np.arange(2) + offset, heights, width=0.31, color=color)
        ax.bar_label(bars, labels=[f"{value:.0%}" for value in heights], padding=5, fontsize=20)
    ax.set(xlim=(-0.6, 1.6), ylim=(0, 0.57), xticks=[0, 1],
           xticklabels=["Full year", "Winter"], yticks=[0, 0.25, 0.5])
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    text(1.10, 38.18, "PVGIS model calibrated to Sheffield Solar PV_Live.", 21, color=MUTED)

    appliance_example()
    rule(39.03)
    text(1.10, 39.31,
         "Sources   Pullinger et al. (2021), IDEAL   ·   Steegen et al. (2016), multiverse analysis   ·   "
         "Paparrizos & Gravano (2015), k-Shape   ·   European Commission JRC, PVGIS   ·   Sheffield Solar, PV_Live",
         18, color=MUTED)


def appliance_example():
    heading(15.37, 33.10, "Inside one evening peak")
    text(15.37, 33.84, "IDEAL home 65 · 16 March 2018 · local time · 5-minute means", 22)
    text(15.37, 34.42, "━  Whole home", 21, color=INK)
    text(20.38, 34.42, "■  Dishwasher", 21, color=OCHRE)
    text(25.12, 34.42, "■  All other use", 21, color="#52716B")

    day = pd.Timestamp("2018-03-16")
    data_path = ROOT / "viz2/data/home65/2018-03.json"
    with data_path.open() as f:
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

    ax = axis(16.66, 35.17, 12.16, 2.42)
    ax.axvspan(17, 20, color=CREAM)
    other_kw = kw["mains"] - kw["dishwasher"]
    ax.stairs(other_kw, edges, fill=True, color="#A3BCB2", linewidth=0)
    ax.stairs(kw["mains"], edges, baseline=other_kw, fill=True, color="#C47A16", linewidth=0)
    ax.stairs(kw["mains"], edges, baseline=None, color=INK, linewidth=2)
    ax.set(xlim=(16, 21), xticks=np.arange(16, 22),
           xticklabels=[f"{hour}:00" for hour in range(16, 22)])
    ax.set_ylabel("kW", fontsize=20, rotation=0, labelpad=25)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    peak = frame.iloc[60:240].sum() / 60_000
    text(15.37, 38.18,
         f"5–8 pm: dishwasher {peak.dishwasher:.2f} kWh of {peak.mains:.2f} kWh total.",
         21, color=MUTED)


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
        "Title": "WattWise | Which household routines shape the evening surge?",
        "Author": "CSE 6242 Team 024",
    })


if __name__ == "__main__":
    main()
