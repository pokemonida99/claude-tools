#!/bin/zsh
# 用本機 Topaz Video AI 內建的 ffmpeg 把一個資料夾的素材逐支放大到 1920x1080（不用開 app、不接管螢幕）。
# 用法：topaz_up.sh <原檔資料夾> <輸出資料夾>
# 設定照使用者在 app 裡用的 Proteus（prob-3）。一次一支、已有的跳過。30 秒 60fps 一支約 2 分多鐘。
# 算重工作：跑的時候不要同時出片、跑 whisper 或 Demucs（16GB 會整台重開）。
IN=$1; OUT=$2; [[ -d "$IN" && -n "$OUT" ]] || { echo "用法：topaz_up.sh <原檔資料夾> <輸出資料夾>"; exit 1; }
T="/Applications/Topaz Video AI.app/Contents"
export TVAI_MODEL_DATA_DIR="$T/Resources/models" TVAI_MODEL_DIR="$T/Resources/models"
mkdir -p "$OUT" work/topaz
for f in "$IN"/*.mp4; do
  b=${f:t:r}; b=${b/_480p/}; b=${b/_720p/}; o="$OUT/${b}_1080p_topaz.mp4"
  [[ -s "$o" ]] && { echo "SKIP $o"; continue; }
  s=$(date +%s)
  "$T/MacOS/ffmpeg" -hide_banner -nostdin -y -nostats -v error -i "$f" -sws_flags spline+accurate_rnd+full_chroma_int -color_trc 1 -colorspace 1 -color_primaries 1 \
    -filter_complex "tvai_up=model=prob-3:scale=0:w=1920:h=1080:preblur=0:noise=0:details=0:halo=0:blur=0:compression=0:estimate=20:blend=0.2:device=0:vram=1:instances=1,scale=w=1920:h=1080:flags=lanczos:threads=0,scale=out_color_matrix=bt709[v]" -map "[v]" \
    -c:v hevc_videotoolbox -profile:v main10 -tag:v hvc1 -pix_fmt p010le -allow_sw 1 -b:v 12M -map "0:a?" -c:a copy -movflags +faststart "$OUT/tmp_$b.mp4" > "work/topaz/log_$b.txt" 2>&1
  rc=$?
  if [[ $rc -eq 0 ]]; then mv "$OUT/tmp_$b.mp4" "$o"; echo "OK $o $(( $(date +%s) - s ))s"; else echo "FAIL($rc) $f（看 work/topaz/log_$b.txt）"; rm -f "$OUT/tmp_$b.mp4"; fi
done
# 放大前後格數要一樣（不一樣代表掉格，剪接點會全部錯位）
for f in "$OUT"/*_1080p_topaz.mp4; do echo "${f:t} $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of csv=p=0 "$f")"; done
echo ALL_DONE
