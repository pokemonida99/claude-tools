#!/bin/zsh
# 手寫片名標題字（GPT 畫在純綠底上，再用 title_cut.py 去背）。複製到專案的 cover/ 再改歌名與排法。
# 需要兩張參考圖：
#   refs/glyphs.png      字形表：用標準字型把歌名每個字打出來（白底黑字、字大、一排），防 GPT 寫錯字或寫成簡體
#                        做法：$S/py $S/glyph_sheet.py 陪我去海邊走走 refs/glyphs.png
#   refs/title_style.jpg 風格參考：使用者給的青春片手寫片名字（三種：白色粗筆刷＋粉色錯位疊影／粉色粉筆方塊字／桃紅蠟筆潦草字）
#                        備份在 0720/_共用套件/mv素材/title_style.jpg，複製到 refs/；不要自己找真實電影海報來抄
cd ${0:A:h}; mkdir -p title
G=${GEN:-$HOME/Public/0720/_共用套件/gen.sh}
T="陪我去海邊走走"; N="seven"       # ← 歌名與字數（英文）
BASE="A hand-lettered Chinese movie-title style logotype for a music video. The text is exactly these $N Traditional Chinese characters, in this order: $T. The first reference image shows the correct standard form of every character: every character must be fully legible and correct, with no missing, extra or wrong strokes, in Traditional Chinese exactly as shown. The second reference image is ONLY a style reference for lively hand lettering (do not copy any of its words). Make it look drawn by a real hand, not a font: character sizes clearly vary, the baseline bounces up and down, characters overlap and tuck into each other, one or two strokes are stretched dramatically long, some strokes break with dry-brush texture. Background: one perfectly flat solid pure green color (#00FF00) filling the whole image, with no gradient, no texture, no photo, no shadow on the background. The lettering fills about 85 percent of the width. Do not add any other Chinese text, no credits, no logo, no watermark. 16:9 wide format."
# 三款各一張（同時跑）。分行方式、哪一筆拉長、英文小字寫什麼，照歌名改。
$G title/t1_raw.png "$BASE Style like the top example in the style reference: thick white dry-brush marker strokes, energetic and rounded, with a pale pink (#FFC8E0) offset duplicate layer peeking out behind the white strokes at the lower left, like a misregistered print. Arrange in two staggered lines: 陪我去 on the upper left, 海邊走走 lower and shifted right, with the last stroke of the final 走 swept long to the right. Tucked small at the lower right, in thin white handwritten capitals on three short lines: WALK WITH ME / BY THE / SEA." refs/glyphs.png refs/title_style.jpg &
$G title/t2_raw.png "$BASE Style like the middle example in the style reference: chunky pale pink (#FFC4E4) lettering made with a wide flat chalk paint-marker, blocky and slightly clumsy and cute, rough chalky edges and streaks, strokes drawn as bold slabs. Arrange in two lines: 陪我去 on the first line, 海邊走走 on the second line shifted right and larger. At the lower left, in rough white marker capitals tilted slightly: WALK WITH ME." refs/glyphs.png refs/title_style.jpg &
$G title/t3_raw.png "$BASE Style like the bottom example in the style reference: hot pink (#FF2E93) scratchy oil-pastel crayon lettering, each stroke made of several quick overlapping scribbled lines, tall thin slanted characters rising from lower left to upper right in a single line, raw and youthful; replace a dot in one character with a tiny hand-drawn sun or seashell doodle. Below the line, in pale pink (#FFC4E4) outlined hollow crayon capitals: WALK WITH ME BY THE SEA." refs/glyphs.png refs/title_style.jpg &
wait; ls -la title/*_raw.png
echo "接著：\$S/py \$S/title_cut.py title/t1_raw.png title/t1.png   （t2、t3 同），然後打開 *_chk.jpg 逐字核對"
