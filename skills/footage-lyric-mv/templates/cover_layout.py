# 封面排版：影片截圖（GPT 清晰版）＋透明的手寫標題字＋一行小署名。複製到專案的 cover/ 再改最下面的 make(...)。
# 用法：cd cover && $S/py layout.py [raw]      （加 raw＝底圖用原截圖，不用 GPT 清晰版，做對照用）
# 排版原則：標題放在畫面的空白處（天空、沙灘、暗部），不要壓到人——尤其是臉。排完一定打開成品看。
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RAW = len(sys.argv) > 1 and sys.argv[1] == 'raw'
CF = os.path.expanduser('~/Library/Fonts/jf-openhuninn-2.1.ttf')      # 小署名用粉圓
def shadow(layer, col, blur, op, off=(0, 0)):
    s = Image.new('RGBA', layer.size, (0, 0, 0, 0)); s.paste(col + (255,), off, layer.getchannel('A'))
    s = s.filter(ImageFilter.GaussianBlur(blur)); s.putalpha(s.getchannel('A').point(lambda a: int(a * op))); return s
def make(name, shot, title, x, y, w, rot, sh, credit, dim=1.0):
    """name 輸出檔名；shot 截圖名（shots/ 底下，不含副檔名）；title 標題字（title/ 底下）；x, y 標題左上角；w 標題寬；rot 旋轉角度；
    sh 陰影顏色（挑底圖的深色：藍天用深藍、夕陽用深棕、夜景用深藍黑）；credit＝(x, y, 文字, 顏色)；dim＝底圖壓暗（1.0 不壓）"""
    src = f'shots/{shot}.png' if RAW else f'shots/{shot}_gpt.png'
    im = Image.open(src).convert('RGB').resize((1920, 1080), Image.LANCZOS)
    if dim != 1.0: im = Image.eval(im, lambda v: int(v * dim))
    im = im.convert('RGBA')
    t = Image.open(f'title/{title}.png'); t = t.resize((w, round(w * t.height / t.width)), Image.LANCZOS)
    if rot: t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); L.alpha_composite(t, (x, y))
    cx, cy, ctxt, ccol = credit; d = ImageDraw.Draw(L); f = ImageFont.truetype(CF, 34)
    d.rectangle((cx, cy + 9, cx + 14, cy + 23), fill=ccol + (255,)); d.text((cx + 28, cy - 4), ctxt, font=f, fill=ccol + (255,))
    for layer in (shadow(L, sh, 16, 0.55, (0, 6)), shadow(L, sh, 3, 0.45, (2, 3)), L): im = Image.alpha_composite(im, layer)
    out = f'{"截圖原圖" if RAW else "封面"}_{name}.jpg'; im.convert('RGB').save(out, quality=93); print(out)
C = '製作［A4不想上班］'
# 範例（《陪我去海邊走走》的四張；定案是第 1 張）
make('1_藍天倒影', 's1_sky', 't1', 60, 50, 860, 0, (16, 52, 110), (1010, 150, C, (255, 255, 255)))
make('2_草帽', 's2b_hat', 't3', 40, 590, 900, 0, (255, 255, 255), (70, 520, C, (255, 255, 255)))
make('3_黃昏伸手', 's3_reach', 't1', 1235, 300, 660, 0, (60, 40, 30), (1262, 700, C, (255, 255, 255)))
make('4_海上煙火', 's4_fire', 't2', 80, 60, 900, 0, (6, 12, 40), (70, 1005, C, (255, 255, 255)))
