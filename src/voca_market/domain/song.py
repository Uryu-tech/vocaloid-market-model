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
        thumbnail_url: Optional[str], 
        publish_date: datetime, 
        year: int, 
        niconico_id: Optional[str], 
        duration: int, 
        youtube_id: Optional[str],
        ):
        self.song_id = song_id
        self.title = title
        self.rank = rank
        self.score = score
        self.producer = producer
        self.vocal = vocal
        self.thumbnail_url = thumbnail_url
        self.publish_date = publish_date
        self.year = year
        self.niconico_id = niconico_id
        self.duration = duration
        self.youtube_id = youtube_id

if __name__ == "__main__":
    song = Song(
        song_id=1322,
        title="メルト",
        rank=1,
        score=1710,
        producer=["ryo"],
        vocal=["初音ミク"],
        thumbnail_url="https://i1.ytimg.com/vi/BDDYKsNRW3k/hqdefault.jpg",
        publish_date=datetime.fromisoformat("2007-12-07T00:00:00+00:00"),
        year=2007,
        niconico_id="sm1715919",
        duration=256,
        youtube_id=None,
    )
    print(song.title)
    print(song.producer)
    print(song.vocal)
    print(song.publish_date)
    print(song.youtube_id)