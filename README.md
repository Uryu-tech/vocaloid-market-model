# VOCALOID Market Model

## 収集メディアの品質検証

メタデータCSVを正本として、指定年のサムネイルと音源の対応、サイズ、完全重複、JPEGの完全デコード、WAVのprobe・完全デコードを検証します。タイトルからファイル名は生成しません。CSVの `duration` と `check` は判定に使わず、音源時間は実行時に取得してレポートにだけ記録します。

必要条件は Python 3.9以上、Pillow、`ffprobe`、`ffmpeg` です。Python依存関係は次で導入できます。

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

2007年の実行例：

```bash
python -m voca_market.validation.cli \
  --year 2007 \
  --metadata-csv data/master/metadata_master.csv \
  --project-root . \
  --thumbnail-dir data/raw/thumbnail/2007 \
  --audio-dir data/raw/audio/2007 \
  --report-dir outputs/media_validation/2007 \
  --expected-count 100 \
  --min-thumbnail-bytes 1024 \
  --min-audio-bytes 10240
```

終了コードは合格時 `0`、検証問題が1件以上ある場合 `1`、引数・入力エラー時 `2` です。出力は曲単位の `songs.csv`、問題単位の `issues.csv`、設定・入力ハッシュ・ツールバージョン・集計を含む `summary.json` の3ファイルです。入力CSVやrawメディアは変更しません。

テストは `python -m pytest` で実行します。
