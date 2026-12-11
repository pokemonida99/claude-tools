#!/bin/zsh
# 歌的前置：整理音檔 →（沒有分軌就）Demucs 分離人聲 → whisper 逐字時間 → 結構分析。
# 用法：song_prep.sh <歌.mp3> [人聲分軌] [伴奏分軌]      （在專案資料夾執行，先寫好 lyrics.txt）
# 產出：song/full.mp3、full.wav、vocal.wav、inst.wav、song/whisper/vocal.json、song/rough.json
# 環境變數：LANG2=zh（whisper 語言）
# 重工作（Demucs、whisper）：跑的時候不要同時出片或跑 Topaz。
S=${0:A:h}; SONG=$1; V=$2; I=$3; L=${LANG2:-zh}
[[ -f "$SONG" ]] || { echo "用法：song_prep.sh <歌.mp3> [人聲分軌] [伴奏分軌]"; exit 1; }
mkdir -p song/whisper work
[[ "${SONG:A}" == "${PWD}/song/full.mp3" ]] || cp "$SONG" song/full.mp3
ffmpeg -nostdin -y -v error -i song/full.mp3 -ac 1 -ar 22050 song/full.wav
if [[ -z "$V" ]]; then
  echo "沒有給人聲分軌 → Demucs 分離（CPU，幾分鐘）"
  # Demucs 一定用 CPU（Mac GPU 會報錯），並釘 Python 3.11＋torch 2.5.1
  uvx --python 3.11 --with "torch==2.5.1" --with "torchaudio==2.5.1" --with soundfile --from demucs \
    demucs -d cpu -n htdemucs --two-stems vocals -o work/demucs song/full.mp3 > work/demucs.log 2>&1 || { echo "Demucs 失敗，看 work/demucs.log"; exit 1; }
  V=work/demucs/htdemucs/full/vocals.wav; I=work/demucs/htdemucs/full/no_vocals.wav
fi
ffmpeg -nostdin -y -v error -i "$V" -ac 1 -ar 22050 song/vocal.wav
[[ -n "$I" ]] && ffmpeg -nostdin -y -v error -i "$I" -ac 1 -ar 22050 song/inst.wav
# whisper：把歌詞前幾句當提示，專有名詞與用字會準一些
P=""; [[ -f lyrics.txt ]] && P="以下是繁體中文歌詞：$(grep -v '^\[' lyrics.txt | grep -v '^#' | grep -v '^$' | head -6 | tr '\n' '，')"
whisper song/vocal.wav --model medium --language $L --word_timestamps True --output_format json --output_dir song/whisper \
  --initial_prompt "$P" --condition_on_previous_text False > song/whisper/log.txt 2>&1 || { echo "whisper 失敗，看 song/whisper/log.txt"; exit 1; }
$S/py $S/structure.py
