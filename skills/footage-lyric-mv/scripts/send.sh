#!/bin/zsh
# 傳送版：把成片壓成 720p、約 27MB 以內（Remote Control 傳檔與手機預覽用），兩次編碼。
# 用法：send.sh <成片.mp4> [目標MB=27]      → 同資料夾的 <成片>_send.mp4
# 橫式縮成 1280x720、直式縮成 720x1280；格率不動。完整版另外複製到雲端硬碟，不要拿傳送版當成品。
zmodload zsh/mathfunc
f=$1; MB=${2:-27}; o=${f:r}_send.mp4; mkdir -p work
IFS=, read w h <<< "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f")"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
(( w >= h )) && sc="1280:-2" || sc="-2:1280"
kb=$(( int(MB * 8192 / dur) - 128 )); (( kb > 2500 )) && kb=2500
echo "長度 ${dur}s → 影像 ${kb}k"
ffmpeg -nostdin -y -v error -i "$f" -vf scale=${sc}:flags=lanczos -c:v libx264 -preset slow -b:v ${kb}k -pass 1 -passlogfile work/_send -an -f mp4 /dev/null && \
ffmpeg -nostdin -y -v error -i "$f" -vf scale=${sc}:flags=lanczos -c:v libx264 -preset slow -b:v ${kb}k -pass 2 -passlogfile work/_send -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$o" && \
rm -f work/_send*; ls -la "$o"
