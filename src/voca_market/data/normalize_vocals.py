import pandas as pd

def normalize_vocal(name):
    if pd.isna(name):
        return ""
    name = str(name).strip()
    if name == "":
        return ""
    if "初音ミク" in name:
        return "初音ミク"
    if "鏡音リン" in name:
        return "鏡音リン"
    if "巡音ルカ" in name:
        return "巡音ルカ"
    if "鏡音レン" in name:
        return "鏡音レン"
    if "KAITO" in name:
        return "KAITO"
    if "MEIKO" in name:
        return "MEIKO"
    if "重音テト" in name:
        return "重音テト"
    if "GUMI" in name or "Megpoid" in name:
        return "GUMI"
    if "結月ゆかり" in name:
        return "結月ゆかり"
    if "神威がくぽ" in name:
        return "神威がくぽ"
    if "桜乃そら" in name:
        return "桜乃そら"
    if "音街ウナ" in name:
        return "音街ウナ"
    if "宮舞モカ" in name:
        return "宮舞モカ"
    if "猫村いろは" in name:
        return "猫村いろは"
    if "弦巻マキ" in name:
        return "弦巻マキ"
    if "小春六花" in name:
        return "小春六花"
    if "ずんだもん" in name:
        return "ずんだもん"
    if "IA" in name:
        return "IA"
    if "VY2V3" in name:
        return "VY2V3"
    if "女声1" in name:
        return "女声1"
    if "歌愛ユキ" in name:
        return "歌愛ユキ"
    if "氷山キヨテル" in name:
        return "氷山キヨテル"
    if "VY1V4" in name:
        return "VY1V4"
    if "ナースロボ＿タイプＴ" in name:
        return "ナースロボ＿タイプＴ"
    if "花隈千冬" in name:
        return "花隈千冬"
    if "心華" in name:
        return "心華"
    if "Fukase" in name:
        return "Fukase"
    if "miki" in name:
        return "miki"
    if "flower" in name:
        return "flower"
    if "桃音モモ" in name:
        return "桃音モモ"
    if "夏色花梨" in name:
        return "夏色花梨"
    if "MIRO" in name:
        return "MIRO"
    if "琴葉茜" in name:
        return "琴葉茜"
    if "琴葉葵" in name:
        return "琴葉葵"
    return name

def san_vocals(vocal):
    vocals = []
    for name in str(vocal).split(';'):
        normalized = normalize_vocal(name)
        vocals.append(normalized)
    return vocals 

