# 檢查字型有沒有缺字（手寫字型常缺字，缺了畫面上會是空白或方框）。
# 用法：$S/py $S/glyphs.py [字型檔]      （不給字型就讀 js/config.js 的 font；檢查 js/data.js 的歌詞＋config 的歌名、小字、標記）
import json, re, sys
from PIL import ImageFont
cfg = open('js/config.js', encoding='utf-8').read()
font = sys.argv[1] if len(sys.argv) > 1 else re.search(r"font:\s*'([^']+)'", cfg).group(1)
D = json.loads(open('js/data.js', encoding='utf-8').read().split('window.DATA=')[1].rstrip().rstrip(';'))
txt = set(''.join(l['text'] for p in D['passes'] for l in p['lines']))
for k in ('title', 'credit', 'mark'):
    m = re.search(k + r":\s*'([^']*)'", cfg)
    if m: txt |= set(m.group(1))
f = ImageFont.truetype(font, 60); miss = f.getmask('\U00030000')   # 一個幾乎不可能有的字，拿它的樣子當「缺字方框」
bad = []
for c in sorted(txt - {' ', '　'}):
    m = f.getmask(c)
    if m.getbbox() is None or (m.size == miss.size and bytes(m) == bytes(miss)): bad.append(c)
print(f'{font}：檢查 {len(txt)} 個字，缺字：{bad if bad else "無"}')
