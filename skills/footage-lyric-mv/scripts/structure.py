# 歌的結構：人聲在哪幾段有聲音、速度與拍點、每 0.5 秒的音量、伴奏「重拍進場」與「全停」的時間。
# 用法：$S/py $S/structure.py      （讀 song/full.wav、vocal.wav、inst.wav（沒有就用 full）→ song/rough.json）
# 這些時間是排剪接表用的：重拍進場適合對「炸開、轉場」的畫面，全停適合對特寫或定格。
import json, os, numpy as np, librosa
sr = 22050
v, _ = librosa.load('song/vocal.wav', sr=sr, mono=True)
f, _ = librosa.load('song/full.wav', sr=sr, mono=True)
ins, _ = librosa.load('song/inst.wav' if os.path.exists('song/inst.wav') else 'song/full.wav', sr=sr, mono=True)
dur = len(f) / sr
# 人聲段落
hop = 220; e = librosa.feature.rms(y=v, frame_length=1024, hop_length=hop)[0]; e = e / np.percentile(e, 99); t = np.arange(len(e)) * hop / sr
segs = []; s = None
for i, on in enumerate(e > 0.06):
    if on and s is None: s = i
    if not on and s is not None: segs.append([float(t[s]), float(t[i])]); s = None
if s is not None: segs.append([float(t[s]), float(t[-1])])
phr = []
for a, b in segs:
    if phr and a - phr[-1][1] < 0.45: phr[-1][1] = b
    else: phr.append([a, b])
phr = [[round(a, 2), round(b, 2)] for a, b in phr if b - a > 0.25]
print(f'長度 {dur:.2f} 秒\n人聲段落（起–迄，間隔 >0.45 秒才分段）：')
for a, b in phr: print(f'  {a:7.2f} – {b:7.2f}  ({b - a:.2f})')
# 速度與拍點
tempo, beats = librosa.beat.beat_track(y=f, sr=sr, units='time'); tempo = float(np.atleast_1d(tempo)[0])
print(f'速度約 {tempo:.1f} BPM（一拍 {60 / tempo:.3f} 秒、一小節 {240 / tempo:.2f} 秒），拍點 {len(beats)} 個，第一拍 {beats[0]:.2f}')
# 音量（每 0.5 秒一格，0–9）
lv = librosa.feature.rms(y=f, frame_length=4096, hop_length=sr // 2)[0]; lv = lv / lv.max()
print('整首音量（每格 0.5 秒，每列 20 秒）：')
bar = ''.join(str(min(9, int(x * 10))) for x in lv)
for k in range(0, len(bar), 40): print(f'  {k / 2:6.1f}  {bar[k:k + 40]}')
# 伴奏的重拍進場／全停：比較前後各 1 秒的能量
h2 = 512; r = librosa.feature.rms(y=ins, frame_length=2048, hop_length=h2)[0]; r = r / np.percentile(r, 99); fps = sr / h2; w = int(fps)
oenv = librosa.onset.onset_strength(y=ins, sr=sr, hop_length=h2)
on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=h2, backtrack=False, units='time')
drops = []; quiet = []
for i in range(w, len(r) - w, max(1, w // 10)):
    a, b = r[i - w:i].mean(), r[i:i + w].mean()
    if b > 0.35 and b > 2.2 * (a + 0.02): drops.append(i / fps)
    if a > 0.3 and b < 0.25 * a: quiet.append(i / fps)
def group(xs, snap):
    out = []
    for x in xs:
        if out and x - out[-1][-1] < 1.5: out[-1].append(x)
        else: out.append([x])
    res = []
    for g in out:
        m = float(np.median(g))
        if snap and len(on):
            j = int(np.argmin(np.abs(on - m)))
            if abs(on[j] - m) < 0.6: m = float(on[j])
        res.append(round(m, 2))
    return res
drops, quiet = group(drops, True), group(quiet, False)
print('伴奏重拍進場（約）：', drops)
print('伴奏突然變小／全停（約）：', quiet)
print('以上是粗估，要對拍的點請用 spec.py 或逐段看波形再確認到 0.05 秒內。')
json.dump({'dur': round(dur, 3), 'phr': phr, 'tempo': tempo, 'beats': [round(float(b), 3) for b in beats], 'drops': drops, 'quiet': quiet}, open('song/rough.json', 'w'))
