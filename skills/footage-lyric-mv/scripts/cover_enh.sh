#!/bin/zsh
# 封面底圖：把影片截圖交給 GPT「只弄清晰、什麼都不改」，再跟原截圖並排比對臉有沒有被改。
# 用法：cover_enh.sh <截圖.png> […]       → 同資料夾的 <名稱>_gpt.png ＋ <名稱>_cmp.jpg（左原圖、右 GPT 版，中央放大）
# 截圖先這樣抽（成片或 Topaz 放大後的素材都可以，選人物清楚、有空白處放標題的那一格）：
#   ffmpeg -nostdin -ss 25.4 -i 素材/02_躺椅.mp4 -frames:v 1 cover/shots/s2_hat.png
# 比對重點：五官、表情、髮型、手、衣服有沒有變；變了就重生或直接用原截圖。使用者明講過不要「太 AI」的人物。
G=${GEN:-$HOME/Public/0720/_共用套件/gen.sh}   # 測試時可用 GEN 換掉
P="Restore and enhance the attached photo into a clean, sharp, high-resolution version of the SAME photo. This is a still frame from a video, so it is slightly soft. Keep everything exactly as it is: the same person with exactly the same face, expression, hairstyle, pose, hands, clothing, the same background, composition, framing, lighting and colors. Do not redraw, beautify, restyle or change the face or body in any way, do not add or remove anything, do not add text. Only make it look like a crisp, well-focused original photograph with natural skin texture, fine hair detail and natural film grain. Same 16:9 framing"
for s in "$@"; do $G "${s:r}_gpt.png" "$P" "$s" & done; wait
for s in "$@"; do g="${s:r}_gpt.png"; [[ -s "$g" ]] || { echo "FAIL $g"; continue; }
  ffmpeg -nostdin -y -v error -i "$s" -i "$g" -filter_complex "[0]scale=1920:1080,split[a0][a1];[1]scale=1920:1080:flags=lanczos,split[b0][b1];[a0]scale=960:-2[a];[b0]scale=960:-2[b];[a1]crop=640:640:640:120,scale=960:-2[ac];[b1]crop=640:640:640:120,scale=960:-2[bc];[a][b]hstack[t];[ac][bc]hstack[c];[t][c]vstack" -q:v 3 "${s:r}_cmp.jpg" && echo "${s:r}_cmp.jpg"
done
echo "下排是畫面中央上方 640x640 的放大；臉不在那裡的話，改 crop 的 x:y 再比一次。"
