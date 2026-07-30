from voca_market.data.song_loader import load_songs
import pandas as pd

def calculate_yearly_duration_stats(song_pool):
    records = []
    for song in song_pool:
        records.append({"year": song.year, "duration": song.duration})
    df = pd.DataFrame(records)
    yearly_stats = (
        df.groupby("year")["duration"]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .reset_index()
    )
    return yearly_stats

if __name__ == "__main__":
    song_pool = load_songs()
    print("duration ref test: song_pool[0].duration -",song_pool[0].duration)
    yearly_stats = calculate_yearly_duration_stats(song_pool)
    print(yearly_stats)
