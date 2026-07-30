from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from voca_market.data.song_loader import load_songs
from voca_market.features.duration_features import calculate_yearly_duration_stats


if __name__ == "__main__":
    song_pool = load_songs()
    duration_df = pd.DataFrame(
        [{"year": song.year, "duration": song.duration} for song in song_pool]
    )

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    periods = [
        (
            2007,
            2019,
            "Distribution of Song Duration: 2007–2019",
            "duration_boxplot_2007_2019",
        ),
        (
            2020,
            2026,
            "Distribution of Song Duration: 2020–2026",
            "duration_boxplot_2020_2026",
        ),
    ]

    for start_year, end_year, title, filename_stem in periods:
        years = list(range(start_year, end_year + 1))
        period_df = duration_df[duration_df["year"].between(start_year, end_year)]
        period_songs = [
            song for song in song_pool if start_year <= song.year <= end_year
        ]
        yearly_stats = calculate_yearly_duration_stats(period_songs)
        mean_by_year = yearly_stats.set_index("year")["mean"]

        durations_by_year = [
            period_df.loc[period_df["year"] == year, "duration"] for year in years
        ]
        mean_values = [mean_by_year.loc[year] for year in years]
        positions = range(1, len(years) + 1)

        views = [
            (1500, title, f"{filename_stem}.png"),
            (400, f"{title} (Zoomed)", f"{filename_stem}_zoom.png"),
        ]

        for y_max, view_title, filename in views:
            figure = plt.figure(figsize=(10, 6))
            plt.boxplot(durations_by_year, tick_labels=years)
            plt.scatter(
                positions,
                mean_values,
                color="tab:red",
                marker="o",
                label="Mean",
                zorder=3,
            )
            plt.title(view_title)
            plt.xlabel("Year")
            plt.ylabel("Duration [sec]")
            plt.ylim(0, y_max)
            plt.xticks(rotation=45)
            plt.grid(axis="y", alpha=0.3)
            plt.legend()
            figure.tight_layout()
            figure.savefig(output_dir / filename, dpi=300, bbox_inches="tight")

    plt.show()
