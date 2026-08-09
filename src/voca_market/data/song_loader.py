import pandas as pd
from voca_market.domain.song import Song
from voca_market.data.normalize_vocals import san_vocals
from datetime import datetime

def row_to_song(row):
    row = row.where(pd.notna(row), None)
    song = Song(
        song_id=row['song_id'], 
        title=row['title'], 
        year=row['year'], 
        rank=row['rank'], 
        score=row['score'], 
        producer=row['producer'].split(';'), 
        vocal=san_vocals(row['vocal']),  
        audio_path=row['audio_path'],
        thumbnail_path=row['thumbnail_path'],
        publish_date=pd.to_datetime(row['publishDate']),
        )    
    return song

def load_songs(path="data/master/metadata_master.csv"):
    df = pd.read_csv(path, encoding="utf-8")
    song_pool = []
    for index, row in df.iterrows():
        song = row_to_song(row)
        song_pool.append(song)
    return song_pool
    
if __name__ == "__main__":
    song_pool = load_songs()
    print(vars(song_pool[0]))