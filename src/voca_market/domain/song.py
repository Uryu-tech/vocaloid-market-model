from datetime import datetime
from typing import List, Optional

class Song:
    def __init__(
        self, 
        song_id: int, 
        title: str, 
        rank: int, 
        score: int, 
        producer: List[str],
        vocal: List[str], 
        audio_path: Optional[str],
        thumbnail_path: Optional[str], 
        publish_date: datetime, 
        year: int, 
        ):
        self.song_id = song_id
        self.title = title
        self.rank = rank
        self.score = score
        self.producer = producer
        self.vocal = vocal
        self.audio_path = audio_path
        self.thumbnail_path = thumbnail_path
        self.publish_date = publish_date
        self.year = year

if __name__ == "__main__":
    song = Song(
        song_id=1322,
        title="メルト",
        rank=1,
        score=1710,
        producer=["ryo"],
        vocal=["初音ミク"],
        audio_path="data/raw/audio/2007/メルト.wav",
        thumbnail_url="data/raw/thumbnail/2007/メルト.jpg",
        publish_date=datetime.fromisoformat("2007-12-07T00:00:00+00:00"),
        year=2007,
    )
    print(song.title)
    print(song.producer)
    print(song.vocal)
    print(song.publish_date)