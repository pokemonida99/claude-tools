#!/bin/zsh
# 盤點素材：每支素材找鏡頭切點＋做一張「一秒一格」的總覽圖。
# 用法：shots.sh <素材資料夾> [門檻=0.25]      （在專案資料夾執行）
# 產出：work/shots/cuts.json（base.py 會自動讀，用來擋「一顆鏡頭混到下一個畫面」）
#       work/shots/s_<編號>.jpg（每列 6 格，左上＝第 0 秒，往右往下每格 +1 秒）
# 素材檔名要用「編號_說明.mp4」（01_白襯衫.mp4），編號就是剪接表裡用的代號。
zmodload zsh/mathfunc
D=$1; TH=${2:-0.25}; [[ -d "$D" ]] || { echo "用法：shots.sh <素材資料夾> [門檻]"; exit 1; }
mkdir -p work/shots; J=work/shots/cuts.json; echo "{" > $J; first=1
for f in "$D"/*.mp4; do
  n=${${f:t}%%_*}
  IFS=, read w h rate frames <<< "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of csv=p=0 "$f")"
  fps=$(( 1.0 * ${rate%/*} / ${rate#*/} )); dur=$(( frames / fps )); rows=$(( (int(dur) + 5) / 6 ))
  # 注意：showinfo 的輸出要在預設 log 等級才看得到，這裡不能加 -v error
  cuts=$(ffmpeg -nostdin -i "$f" -vf "scale=320:-2,select='gt(scene,$TH)',showinfo" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 | awk -v fps=$fps '{printf "%s%d", (NR>1?", ":""), int($1*fps+0.5)}')
  ffmpeg -nostdin -y -v error -i "$f" -vf "fps=1,scale=384:-2,tile=6x$rows" -frames:v 1 -q:v 4 work/shots/s_$n.jpg
  printf "%s: %sx%s %.0ffps %d 格（%.2f 秒） 切點（格）：[%s]\n" $n $w $h $fps $frames $dur "$cuts"
  [[ $first -eq 1 ]] || echo "," >> $J; first=0
  printf '  "%s": {"file": "%s", "fps": %.3f, "frames": %d, "cuts": [%s]}' $n "$f" $fps $frames "$cuts" >> $J
done
echo "\n}" >> $J
echo "wrote $J、work/shots/s_*.jpg"
echo "門檻 0.25 會漏掉柔和的切點、也會把大動作誤判成切點：對著總覽圖逐支核對；可疑的地方用 near.sh 看前後各格。"
