# 歌詞逐字時間「初稿」：whisper 的字時間 → 跟 lyrics.txt 逐字比對 → 貼到最近的人聲起音。
# 用法：$S/py $S/align.py       （讀 lyrics.txt、song/vocal.wav、song/whisper/vocal.json → song/timing0.json、song/audio.json）
# lyrics.txt：一行一句，用 [段名] 分段（[v1] [pre] [c1] [c2]…），照「實際唱的」寫，副歌唱幾次就寫幾次。
# 這只是初稿：whisper 會漏字、聽錯、整段認不出（哼唱、長音），一定要接著用 spec.py 看頻譜圖校正。
import json, difflib, numpy as np, librosa
y, sr = librosa.load('song/vocal.wav', sr=22050, mono=True); hop = 128
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, backtrack=True, units='time', delta=0.06, wait=4)
json.dump({'onsets2': [round(float(t), 3) for t in on]}, open('song/audio.json', 'w'))
keep = lambda c: c.isalnum()
try:
    from zhconv import convert; norm = lambda c: convert(c, 'zh-hant')    # whisper 有時輸出簡體，比對前統一轉成繁體
except ImportError: norm = lambda c: c
# whisper 的字
wc = []
for s in json.load(open('song/whisper/vocal.json'))['segments']:
    for w in s.get('words', []):
        txt = [c for c in w['word'] if keep(c)]
        for i, c in enumerate(txt): wc.append((c, w['start'] + (w['end'] - w['start']) * i / len(txt)))
# 歌詞
lines = []; sec = 'a'
for raw in open('lyrics.txt', encoding='utf-8'):
    raw = raw.strip()
    if not raw or raw.startswith('#'): continue
    if raw.startswith('[') and raw.endswith(']'): sec = raw[1:-1]; continue
    lines.append((sec, raw))
lc = []  # (行, 行內第幾個字, 字)
for li, (_, text) in enumerate(lines):
    for ci, c in enumerate(text):
        if keep(c): lc.append((li, ci, c))
m = difflib.SequenceMatcher(None, [norm(c) for *_, c in lc], [norm(c) for c, _ in wc], autojunk=False)
tm = {}
for a, b, n in m.get_matching_blocks():
    for k in range(n): tm[a + k] = wc[b + k][1]
known = sorted(tm)
out = []; warn = 0
for li, (sec, text) in enumerate(lines):
    idx = [k for k, (l, _, _) in enumerate(lc) if l == li]; ts = []; hit = 0
    for ci, c in enumerate(text):
        k = next((k for k in idx if lc[k][1] == ci), None)
        if k is None: ts.append(None); continue   # 標點：等一下補
        if k in tm: t = tm[k]; hit += 1
        elif known and known[0] <= k <= known[-1]: t = float(np.interp(k, known, [tm[x] for x in known]))   # 沒對到的字：在前後對到的字之間平均分
        elif known and k > known[-1]: t = tm[known[-1]] + 0.3 * (k - known[-1])   # whisper 後面整段沒聽到：每字 0.3 秒往後排，只是佔位
        elif known: t = max(0.0, tm[known[0]] - 0.3 * (known[0] - k))
        else: t = 0.0
        j = int(np.argmin(np.abs(on - t))) if len(on) else 0
        ts.append(round(float(on[j]), 3) if len(on) and abs(on[j] - t) < 0.14 else round(float(t), 3))
    for i, t in enumerate(ts):   # 標點跟著前一個字
        if t is None: ts[i] = round((ts[i - 1] if i else next(x for x in ts if x is not None)) + 0.05, 3)
    for i in range(1, len(ts)):  # 時間不可倒退
        if ts[i] <= ts[i - 1]: ts[i] = round(ts[i - 1] + 0.08, 3)
    ok = hit / max(1, len(idx)); flag = '' if ok >= 0.6 else ('  ← whisper 完全沒聽到，時間是佔位（重複的副歌用 fix.json 的 copy）' if hit == 0 else '  ← whisper 只對到 %d/%d 個字，這行要手校' % (hit, len(idx))); warn += bool(flag)
    out.append({'sec': sec, 'text': text, 't': ts})
    print(f'{li:3d} {sec:5s} {text}  ' + ' '.join(f'{t:.2f}' for t in ts) + flag)
json.dump(out, open('song/timing0.json', 'w'), ensure_ascii=False, indent=0)
print(f'歌詞 {len(lines)} 行；whisper 字 {len(wc)} 個、對到 {len(tm)} 個；起音 {len(on)} 個；要手校的行 {warn}')
