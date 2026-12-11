# 人聲頻譜圖＋起音候選線（青色，下方有秒數）＋目前的歌詞字時間（黃色，標著字）。對拍就靠這張圖。
# 用法：$S/py $S/spec.py <起秒> <迄秒> <輸出.jpg> [每列秒數=5] [時間檔=song/timing.json，沒有就用 timing0.json]
# 看法：每個字的黃線要落在那個音「開始變亮」的地方（起音），不是亮的中間。子音（ㄑ、ㄏ、ㄙ）在高頻有一小片雜訊，是很好的定位點。
import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; per = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0
TF = sys.argv[5] if len(sys.argv) > 5 else ('song/timing.json' if os.path.exists('song/timing.json') else 'song/timing0.json')
W, H = 1900, 260; V = 'song/vocal.wav'; os.makedirs(os.path.dirname(out) or '.', exist_ok=True); tmp = out + '._sp.png'
au = json.load(open('song/audio.json')); T = json.load(open(TF))
FP = next(p for p in (os.path.expanduser('~/Library/Fonts/Iansui-Regular.ttf'), '/System/Library/Fonts/STHeiti Medium.ttc') if os.path.exists(p))
f = ImageFont.truetype(FP, 26); fs = ImageFont.truetype(FP, 14)
rows = []; t = a
while t < b - 1e-6: rows.append((t, min(t + per, b))); t += per
o = Image.new('RGB', (W, len(rows) * (H + 56)), 'black'); d = ImageDraw.Draw(o)
for k, (s, e) in enumerate(rows):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(s), '-t', str(per), '-i', V, '-lavfi', f'showspectrumpic=s={W}x{H}:legend=0:scale=log:stop=5000:color=magma', tmp], check=True)
    y0 = k * (H + 56) + 28; o.paste(Image.open(tmp).convert('RGB'), (0, y0))
    X = lambda tt: int((tt - s) / per * W)
    q = round(s, 1)
    while q <= e + 1e-6:
        half = abs(q * 2 - round(q * 2)) < 1e-6
        d.line([(X(q), y0 - (8 if half else 4)), (X(q), y0)], fill='white')
        if half: d.text((X(q) + 2, y0 - 24), f'{q:g}', fill='white', font=fs)
        q = round(q + 0.1, 1)
    for t0 in au['onsets2']:
        if s <= t0 < e: d.line([(X(t0), y0 + H - 40), (X(t0), y0 + H)], fill=(0, 255, 255)); d.text((X(t0) + 2, y0 + H + 2), f'{t0:.2f}'[-5:], fill=(0, 255, 255), font=fs)
    for L in T:
        for c, t0 in zip(L['text'], L['t']):
            if s <= t0 < e: d.line([(X(t0), y0), (X(t0), y0 + H - 44)], fill=(255, 255, 0), width=2); d.text((X(t0) + 3, y0 + 2), c, fill=(255, 255, 0), font=f, stroke_width=2, stroke_fill='black')
os.remove(tmp); o.save(out, quality=80); print(out, '（時間檔', TF + '）')
