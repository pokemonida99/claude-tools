# 歌詞逐字時間「定稿」：初稿（song/timing0.json）＋手動校正（song/fix.json）→ song/timing.json ＋ js/data.js
# 用法：$S/py $S/timing.py
# song/fix.json（都可省略；範例在 templates/fix.example.json）：
#   "lines": {"行號": [每個字的秒數…]}          看頻譜圖手校的行（行號＝align.py 印出來最左邊的數字；字數要跟歌詞一樣）
#   "copy":  [{"to": "c2", "from": "c1", "guess": 9.42}]
#            重複的段落（副歌）不用每次重校：把校好的 from 段當樣板，整段平移到 to 段。guess＝兩段大約差幾秒，
#            程式用人聲起音的形狀在 guess ±0.6 秒內找最吻合的位移，再把每個字貼到附近 0.07 秒內的起音。
#            兩段的歌詞要逐字相同。平移後某個字還是不準，就在 "lines" 裡單獨覆寫那一行（lines 的優先權最高）。
#   "x":     {"行號": 0.745}                    那一行的水平中心（畫面寬的幾成），用來閃開人臉
#   "extra": [{"id": "out", "soft": 1, "lines": [{"text": "啦啦啦～", "start": 133.4, "hold": 3.2}]}]
#            認不出逐字時間的段落（哼唱、長音）：只給每行的起點，整行一起淡入（soft），hold＝停留幾秒
import json, os, numpy as np, librosa
out = json.load(open('song/timing0.json'))
fix = json.load(open('song/fix.json')) if os.path.exists('song/fix.json') else {}
def apply_lines():
    for k, ts in fix.get('lines', {}).items():
        i = int(k); assert len(ts) == len(out[i]['text']), f'fix.json 第 {k} 行：給了 {len(ts)} 個時間，歌詞「{out[i]["text"]}」有 {len(out[i]["text"])} 個字'
        out[i]['t'] = ts
apply_lines()
if fix.get('copy'):
    y, sr = librosa.load('song/vocal.wav', sr=22050, mono=True); hop = 128; fps = sr / hop
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = np.array(json.load(open('song/audio.json'))['onsets2'])
    for c in fix['copy']:
        src = [o for o in out if o['sec'] == c['from']]; dst = [o for o in out if o['sec'] == c['to']]
        assert src and dst, f"copy：找不到段落 {c['from']} 或 {c['to']}"
        assert [o['text'] for o in src] == [o['text'] for o in dst], f"copy：{c['from']} 和 {c['to']} 的歌詞不一樣，不能當樣板"
        A0, A1 = src[0]['t'][0] - 0.22, src[-1]['t'][-1] + 0.78
        a = env[int(A0 * fps):int(A1 * fps)]; best = (-1, 0)
        for d in np.arange(c['guess'] - 0.6, c['guess'] + 0.6, 1 / fps):
            b = env[int((A0 + d) * fps):int((A0 + d) * fps) + len(a)]
            if len(b) < len(a): continue
            cc = float(np.dot(a - a.mean(), b - b.mean()) / (np.linalg.norm(a - a.mean()) * np.linalg.norm(b - b.mean()) + 1e-9))
            if cc > best[0]: best = (cc, d)
        cc, d = best; print(f"{c['to']} ← {c['from']}：位移 {d:.3f} 秒、吻合度 {cc:.2f}" + ('  ← 吻合度偏低，這段要看頻譜圖確認' if cc < 0.5 else ''))
        for s, t in zip(src, dst):
            ts = []
            for x in s['t']:
                u = x + d; j = int(np.argmin(np.abs(on - u))); ts.append(round(float(on[j]), 3) if abs(on[j] - u) < 0.07 else round(float(u), 3))
            for i in range(1, len(ts)):
                if ts[i] - ts[i - 1] < 0.12: ts[i] = round(s['t'][i] + d, 3)   # 兩個字貼到同一個起音 → 退回樣板的間距
            t['t'] = ts
    apply_lines()
bad = 0
for i, o in enumerate(out):
    mono = all(b > a for a, b in zip(o['t'], o['t'][1:])); nx = out[i + 1]['t'][0] if i + 1 < len(out) else 1e9
    flag = ('' if mono else '  ← 時間倒退') + ('' if o['t'][-1] < nx else '  ← 跟下一行重疊'); bad += bool(flag)
    print(f"{i:3d} {o['sec']:5s} {o['text']}  " + ' '.join(f'{t:.2f}' for t in o['t']) + flag)
json.dump(out, open('song/timing.json', 'w'), ensure_ascii=False, indent=0)
# js/data.js（疊加層讀這個）
passes = []; cur = None; xs = fix.get('x', {})
for i, o in enumerate(out):
    if not cur or cur['id'] != o['sec']: cur = {'id': o['sec'], 'lines': []}; passes.append(cur)
    l = {'text': o['text'], 't': [round(x, 2) for x in o['t']]}
    if str(i) in xs: l['x'] = xs[str(i)]
    cur['lines'].append(l)
for p in fix.get('extra', []):
    passes.append({'id': p['id'], 'soft': p.get('soft', 1), 'lines': [{'text': l['text'], 't': [round(l['start'] + k * 0.07, 2) for k in range(len(l['text']))], 'hold': l.get('hold', 3)} for l in p['lines']]})
os.makedirs('js', exist_ok=True)
open('js/data.js', 'w', encoding='utf-8').write('// 由 timing.py 產生，不要手改；改 song/fix.json 後重跑。\nwindow.DATA=' + json.dumps({'passes': passes}, ensure_ascii=False) + ';\n')
# 每行歌詞「字都出完」的時間：拿去 export.mjs stills 抽格，檢查字有沒有壓到臉
st = [round(l['t'][-1] + 0.3, 2) for p in passes for l in p['lines']]
open('work/still_times.txt', 'w').write(' '.join(str(x) for x in st) + '\n') if os.path.isdir('work') else None
print(f'{len(out)} 行 → song/timing.json、js/data.js；抽格時間寫在 work/still_times.txt' + (f'；有 {bad} 行時間有問題' if bad else ''))
