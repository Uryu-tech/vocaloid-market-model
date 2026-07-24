import pandas as pd
from voca_market.data.song_loader import load_songs
import collections

def count_vocals_by_year(song_pool):
    for year in range(2007, 2027):
        year_song = [song for song in song_pool if song.year==year]
        print(year)
        print(len(year_song))

if __name__=="__main__":
    song_pool = load_songs()
    songs_2007 = [song for song in song_pool if song.year==2007]
    print(len(songs_2007))
    print(len(song_pool))
    counts = count_vocals_by_year(song_pool=song_pool)