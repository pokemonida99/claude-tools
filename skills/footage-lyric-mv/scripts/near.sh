#!/bin/zsh
# 看某支影片某個時間點附近的連續畫面（找切點落在哪一格、找炸開或動作開始的那一格）。
# 用法：near.sh <影片> <起點秒> [每秒幾格=10] [幾格=10] [輸出檔]
# 例：near.sh 素材/02_躺椅.mp4 3.6          → 3.6 秒起每 0.1 秒一格、共 10 格，由左到右
#     near.sh 素材/07_煙火.mp4 7.8 60 12    → 逐格看（60fps 素材）
f=$1; t=$2; r=${3:-10}; n=${4:-10}; o=${5:-work/shots/near_${${f:t}%%_*}_$t.jpg}
mkdir -p ${o:h}
ffmpeg -nostdin -y -v error -ss $t -i "$f" -vf "fps=$r,scale=320:-2,tile=${n}x1" -frames:v 1 -q:v 4 "$o" && echo "$o（第 k 格＝$t + k/$r 秒，k 從 0 起）"
