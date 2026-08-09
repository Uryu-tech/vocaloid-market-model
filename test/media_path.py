import os 
from voca_market.data.song_loader import load_songs

MIN_AUDIO_BYTES = 10 * 1024
MIN_THUMBNAIL_BYTES = 1024

def check_file_size(path, file_type="audio"):
    check = None
    if os.path.isfile(path): 
        file_size = os.path.getsize(path)
        if file_size > 0:
            if file_type=="audio" and file_size > MIN_AUDIO_BYTES:
                check = "OK"
            elif file_type=="thumbnail" and file_size > MIN_THUMBNAIL_BYTES:
                check = "OK"
            else: check = "TOO_SMALL"
        else: check = "ZERO_BYTE"
    else: check = "MISSING"
    return check

if __name__ == "__main__":
    song_pool = load_songs()
    years = range(2007, 2008)

    for year in years:
        print(f"---- test result : {year} ----")
        yearly_song_pool = [song for song in song_pool if song.year==year]
        audio_count = 0
        audio_out_list = []
        for song in yearly_song_pool:
            flag = check_file_size(song.audio_path, "audio")
            if flag == "OK":
                audio_count += 1
            else:
                audio_out_list.append((song.title, flag))
        print("==== audio data ====")
        if audio_count == len(yearly_song_pool):
            print("data all correct")
        else:
            print(audio_out_list)

        thumbnail_count = 0
        thumbnail_out_list = []
        for song in yearly_song_pool:
            flag = check_file_size(song.thumbnail_path, "thumbnail")
            if flag == "OK":
                thumbnail_count += 1
            else:
                thumbnail_out_list.append((song.title, flag))
        print("==== thumbnail data ====")
        if thumbnail_count == len(yearly_song_pool):
            print("data all correct")
        else:
            print(thumbnail_out_list)