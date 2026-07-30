from voca_market.features.duration_features import calculate_yearly_duration_stats
from voca_market.data.song_loader import load_songs
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pymannkendall as mk


def run_mann_kendall(yearly_stats, targets):
    results = {}
    for target in targets:
        results[target] = mk.original_test(yearly_stats[target])
    return results


if __name__ == "__main__":
    song_pool = load_songs()
    yearly_stats = calculate_yearly_duration_stats(song_pool)
    targets = ["mean", "median", "std"]
    period_stats = {
        "2007-2026": yearly_stats,
        "2007-2019": yearly_stats[yearly_stats["year"] < 2020],
        "2020-2026": yearly_stats[yearly_stats["year"] >= 2020],
        "2007-2020": yearly_stats[yearly_stats["year"] <= 2020],
        "2021-2026": yearly_stats[yearly_stats["year"] >= 2021],
    }
    results = {
        period: run_mann_kendall(stats, targets)
        for period, stats in period_stats.items()
    }

    for period, period_results in results.items():
        print(f"==== {period} ====")
        print()
        for target, result in period_results.items():
            print(f"---- {target} ----")
            print(f"trend: {result.trend}")
            print(f"p: {result.p}")
            print(f"Tau: {result.Tau}")
            print(f"slope: {result.slope}")
            print()

    comparison_records = []
    for period, period_results in results.items():
        for target, result in period_results.items():
            comparison_records.append(
                {
                    "period": period,
                    "target": target,
                    "n_years": len(period_stats[period]),
                    "trend": result.trend,
                    "p": result.p,
                    "Tau": result.Tau,
                    "slope": result.slope,
                }
            )
    comparison_df = pd.DataFrame(comparison_records)
    print("==== Comparison ====")
    print(comparison_df.to_string(index=False))
    print()

    mean_result = results["2007-2026"]["mean"]
    median_result = results["2007-2026"]["median"]
    std_result = results["2007-2026"]["std"]

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    years = yearly_stats["year"]
    positions = range(len(yearly_stats))

    fig_mean_median = plt.figure(figsize=(10, 6))
    plt.plot(
        years,
        yearly_stats["mean"],
        color="tab:blue",
        marker="o",
        label="Mean",
    )
    plt.plot(
        years,
        [
            mean_result.intercept + mean_result.slope * position
            for position in positions
        ],
        color="tab:blue",
        linestyle="--",
        label="Mean Sen's slope",
    )
    plt.plot(
        years,
        yearly_stats["median"],
        color="tab:orange",
        marker="s",
        label="Median",
    )
    plt.plot(
        years,
        [
            median_result.intercept + median_result.slope * position
            for position in positions
        ],
        color="tab:orange",
        linestyle="--",
        label="Median Sen's slope",
    )
    plt.title("Temporal Change in Song Duration")
    plt.xlabel("Year")
    plt.ylabel("Duration [sec]")
    plt.xticks(years, rotation=45)
    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.text(
        0.80,
        0.97,
        (
            "Mean\n"
            f"trend: {mean_result.trend}\n"
            f"p = {mean_result.p:.4f}\n"
            f"Tau = {mean_result.Tau:.3f}\n"
            f"slope = {mean_result.slope:.2f} sec/year"
        ),
        transform=plt.gca().transAxes,
        horizontalalignment="left",
        verticalalignment="top",
        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "tab:blue"},
    )
    plt.text(
        0.80,
        0.62,
        (
            "Median\n"
            f"trend: {median_result.trend}\n"
            f"p = {median_result.p:.4f}\n"
            f"Tau = {median_result.Tau:.3f}\n"
            f"slope = {median_result.slope:.2f} sec/year"
        ),
        transform=plt.gca().transAxes,
        horizontalalignment="left",
        verticalalignment="top",
        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "tab:orange"},
    )
    fig_mean_median.tight_layout()
    fig_mean_median.savefig(
        output_dir / "duration_mean_median_trend.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig_std = plt.figure(figsize=(10, 6))
    plt.plot(
        years,
        yearly_stats["std"],
        color="tab:green",
        marker="o",
        label="Standard Deviation",
    )
    plt.plot(
        years,
        [
            std_result.intercept + std_result.slope * position
            for position in positions
        ],
        color="tab:green",
        linestyle="--",
        label="Standard Deviation Sen's slope",
    )
    plt.title("Temporal Change in Duration Variability")
    plt.xlabel("Year")
    plt.ylabel("Standard Deviation [sec]")
    plt.xticks(years, rotation=45)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.text(
        0.73,
        0.97,
        (
            "Standard Deviation\n"
            f"trend: {std_result.trend}\n"
            f"p = {std_result.p:.4f}\n"
            f"Tau = {std_result.Tau:.3f}\n"
            f"slope = {std_result.slope:.2f} sec/year"
        ),
        transform=plt.gca().transAxes,
        horizontalalignment="left",
        verticalalignment="top",
        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "tab:green"},
    )
    fig_std.tight_layout()
    fig_std.savefig(
        output_dir / "duration_std_trend.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.show()
