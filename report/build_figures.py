"""Render the three report figures from the exported WattWise analysis data."""
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "fig"
NAMES = ["Mid-morning", "Late evening", "Steady / daytime", "Early evening", "Sharp morning"]
COLORS = ["#247598", "#75549C", "#277B67", "#BF791A", "#A64575"]
mpl.rcParams.update({"font.size": 8.5, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#C8CFD0"})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def routine_profiles(profiles):
    hours = np.arange(24) + 0.5
    columns = [f"p{hour:02}" for hour in range(24)]
    fig, axes = plt.subplots(2, 3, figsize=(6.15, 2.62), sharex=True, sharey=True, layout="constrained")
    for ax, group in zip(axes.flat, [4, 0, 2, 3, 1]):
        days = profiles.loc[profiles.cluster == group, columns]
        ax.set_title(NAMES[group], loc="left", color=COLORS[group])
        ax.axvspan(17, 20, color="#F4E8D2")
        ax.fill_between(hours, days.quantile(0.25), days.quantile(0.75), color=COLORS[group], alpha=0.19, linewidth=0)
        ax.plot(hours, days.mean(), color=COLORS[group], linewidth=1.5)
        ax.set(xlim=(0, 24), ylim=(0, 0.23), xticks=[0, 6, 12, 18, 24], yticks=[0, .1, .2])
        ax.tick_params(axis="x", labelbottom=True)
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(axis="y", linewidth=0.45, color="#DBDFDE")
        ax.set_axisbelow(True)
    axes.flat[-1].set_axis_off()
    axes.flat[-1].text(.02, .68, "Hourly share of daily energy\nBand: middle 50% of days\nShaded: 5–8 pm UK local time",
                      transform=axes.flat[-1].transAxes, va="top")
    save(fig, "routine-profiles")


def peak_contribution(peak):
    rows = peak.loc[[3, 2, 1, 0, 4]]
    fig, ax = plt.subplots(figsize=(5.25, 1.85), layout="constrained")
    y = np.arange(len(rows))
    ax.barh(y - .17, rows.use_share, height=.28, color="#7B8C90", label="All day")
    ax.barh(y + .17, rows.peak_share, height=.28, color="#BF791A", label="5–8 pm")
    ax.set(xlim=(0, .52), xticks=[0, .1, .2, .3, .4, .5],
           yticks=y, yticklabels=[NAMES[group] for group in rows.index])
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.invert_yaxis()
    ax.legend(frameon=False, ncols=2, loc="lower right")
    save(fig, "peak-contribution")


def spec_curve(routines, settings):
    early = routines.loc[routines.routine.eq("Early-evening")].sort_values("leverage").reset_index(drop=True)
    fig, (curve, effects) = plt.subplots(1, 2, figsize=(6.18, 1.9), layout="constrained")
    for algorithm, fill, label in [("kmeans", "#BF791A", "k-means"), ("kshape", "white", "k-Shape")]:
        subset = early.loc[early.algorithm.eq(algorithm), "leverage"]
        curve.scatter(subset.index + 1, subset, s=16, facecolor=fill, edgecolor="#A75E09", linewidth=.8, label=label)
    curve.axhline(1, color="#788889", linestyle="--", linewidth=.7)
    curve.set(xlabel="Runs sorted by concentration", ylabel="Peak concentration", ylim=(.93, 1.69),
              xticks=[1, 24, 48, 72], yticks=[1, 1.2, 1.4, 1.6])
    curve.legend(frameon=False, loc="upper left", fontsize=7.8)
    for i, (column, label) in enumerate(settings):
        medians = early.groupby(column).leverage.median().to_numpy()
        effects.hlines(i, medians.min(), medians.max(), color="#BF791A", linewidth=1.2)
        effects.scatter(medians, np.full_like(medians, i), s=21, color="#BF791A", edgecolors="white", linewidth=.5)
    effects.set(xlabel="Median peak concentration", yticks=range(len(settings)),
                yticklabels=[label for _, label in settings], xlim=(1.09, 1.65), xticks=[1.1, 1.25, 1.4, 1.55])
    effects.invert_yaxis()
    save(fig, "sensitivity")


def main():
    root = ROOT / "wattwise/clustering/data"
    routine_profiles(pd.read_csv(root / "homeday_profiles_clustered.csv"))
    peak_contribution(pd.read_csv(root / "cluster_peak_summary.csv", index_col="cluster"))
    settings = [("coverage", "Coverage"), ("k", "Groups"), ("algorithm", "Algorithm"),
                ("days", "Days"), ("peak", "Peak definition")]
    spec_curve(pd.read_csv(ROOT / "multiverse/output/routines.csv"), settings)


if __name__ == "__main__":
    main()
