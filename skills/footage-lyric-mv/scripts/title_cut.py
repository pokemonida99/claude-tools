# 綠底的手寫標題字去背 → 透明 PNG（自動裁到字的範圍），並疊在藍底上輸出檢查圖。
# 用法：$S/py $S/title_cut.py <綠底原圖.png> <輸出.png> [要塗掉的框 x0,y0,x1,y1 …]
#   框的座標是「把原圖縮成 1100 寬」之後的位置：GPT 常在英文小字後面多畫「..」或多一個符號，用這個先塗成綠色再去背。
# 去背後一定要看檢查圖：每個字的筆畫對不對（對照字形表）、有沒有多字少字、邊緣有沒有綠邊。
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; boxes = [tuple(int(v) for v in b.split(',')) for b in sys.argv[3:]]
im = Image.open(src).convert('RGB'); s = im.width / 1100
a = np.asarray(im).astype(float)
for x0, y0, x1, y1 in boxes: a[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)] = (0, 255, 0)
mx = np.maximum(a[..., 0], a[..., 2]); g = a[..., 1] - mx
al = 1 - np.clip((g - 30) / (150 - 30), 0, 1)          # 綠得越純越透明
a[..., 1] = np.minimum(a[..., 1], mx + 4)               # 去掉邊緣的綠光
o = Image.fromarray(np.dstack([a, al * 255]).astype('uint8'), 'RGBA')
bb = o.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox(); p = 20
o = o.crop((max(bb[0] - p, 0), max(bb[1] - p, 0), min(bb[2] + p, o.width), min(bb[3] + p, o.height)))
o.save(dst); chk = dst.rsplit('.', 1)[0] + '_chk.jpg'
bg = Image.new('RGBA', o.size, (40, 90, 170, 255)); bg.alpha_composite(o); bg.convert('RGB').resize((o.width // 2, o.height // 2)).save(chk, quality=85)
print(dst, o.size, '檢查圖', chk)
