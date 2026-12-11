# 字形表：用標準字型把歌名打成一排大字（白底黑字），給 GPT 畫手寫標題字時當「每個字長這樣」的參考，防錯字與簡體。
# 用法：$S/py $S/glyph_sheet.py <歌名> [輸出=refs/glyphs.png]
import sys, os
from PIL import Image, ImageDraw, ImageFont
txt = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'refs/glyphs.png'
FP = next(p for p in (os.path.expanduser('~/Library/Fonts/jf-openhuninn-2.1.ttf'), '/System/Library/Fonts/STHeiti Medium.ttc') if os.path.exists(p))   # 粉圓是台灣標準字形
f = ImageFont.truetype(FP, 200); w = int(sum(f.getlength(c) for c in txt)) + 80
im = Image.new('RGB', (w, 320), 'white'); ImageDraw.Draw(im).text((40, 40), txt, font=f, fill='black')
os.makedirs(os.path.dirname(out) or '.', exist_ok=True); im.save(out); print(out, im.size, FP)
