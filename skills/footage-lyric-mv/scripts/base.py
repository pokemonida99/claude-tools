# 底片：照剪接表（專案裡的 edl.py）把素材接成一條。原速、不變速、不補格、每一格只用一次。
# 用法：python3 base.py [--dry]     （在專案資料夾執行）
#   --dry 只檢查並印出每顆鏡頭的時間，不輸出影片（排剪接表時反覆跑這個）
# 產出：work/base.mp4、work/edl.json（export.mjs、base_v.py、cutcheck.sh 會讀）、js/edl.js（疊加層用它知道畫面幾秒結束）
# 會擋下來的錯：一顆鏡頭跨過素材裡的切點（畫面會閃一下別的鏡頭）、超出素材長度、同一段素材用了兩次。
import subprocess, json, os, sys, runpy, glob
C = runpy.run_path('edl.py')
FPS = C.get('FPS', 60); DUR = C['DUR']; W, H = C.get('SIZE', (1920, 1080)); SONG = C.get('SONG', 'song/full.mp3')
info = json.load(open('work/shots/cuts.json')) if os.path.exists('work/shots/cuts.json') else {}
CUTS = {k: list(v['cuts']) for k, v in info.items()}; CUTS.update(C.get('CUTS', {}))      # edl.py 的 CUTS 會整支覆蓋自動偵測的結果
def clip(n):
    if n in C.get('CLIPS', {}): return C['CLIPS'][n]
    if n in info: return info[n]['file']
    g = glob.glob(os.path.join(C.get('CLIP_DIR', '.'), f'{n}_*.mp4')); assert g, f'找不到素材 {n}'; return g[0]
_len = {}
def frames(n):
    if n not in _len: _len[n] = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', clip(n)]).split()[0])
    return _len[n]
tl = 0; out = []; used = {}; errs = []
for name, n, a, end, fr in C['EDL']:
    cnt = fr if fr is not None else round(end * FPS) - tl
    if cnt <= 0: errs.append(f'{name}：長度是 {cnt} 格（結束時間比上一顆還早）'); continue
    f0 = round(a * FPS); f1 = f0 + cnt - 1
    for c in CUTS.get(n, []):
        if f0 < c <= f1: errs.append(f'{name}：混到切點 {c}（用到 {f0}–{f1} 格；切點前最多 {c - f0} 格＝{(c - f0) / FPS:.2f} 秒）')
    if f1 >= frames(n): errs.append(f'{name}：超出素材長度（要到第 {f1} 格，素材只有 {frames(n)} 格）')
    for g0, g1, nm in used.get(n, []):
        if not (f1 < g0 or f0 > g1): errs.append(f'{name} 和 {nm} 重複用到同一段（{max(f0, g0)}–{min(f1, g1)} 格）')
    used.setdefault(n, []).append((f0, f1, name))
    out.append({'name': name, 'clip': n, 'file': clip(n), 'in': f0 / FPS, 'start': tl / FPS, 'frames': cnt, 'dur': cnt / FPS}); tl += cnt
tail = round(DUR * FPS) - tl
for o in out: print(f"{o['start']:7.3f}–{o['start'] + o['dur']:7.3f}  {o['dur']:5.2f}s  {o['name']}　@{o['clip']} {o['in']:.2f}")
print(f'畫面結束 {tl / FPS:.3f}，黑尾 {tail / FPS:.3f} 秒（歌長 {DUR}）')
if tail < 0: errs.append(f'畫面比歌長 {-tail / FPS:.2f} 秒')
if errs: print('\n'.join('✗ ' + e for e in errs)); sys.exit(1)
os.makedirs('work', exist_ok=True); os.makedirs('js', exist_ok=True)
json.dump({'fps': FPS, 'dur': DUR, 'size': [W, H], 'song': SONG, 'end': tl / FPS, 'shots': out}, open('work/edl.json', 'w'), ensure_ascii=False, indent=1)
open('js/edl.js', 'w').write(f'// 由 base.py 產生\nwindow.EDL={{"end":{tl / FPS:.4f},"dur":{DUR}}};\n')
if '--dry' in sys.argv: print('檢查通過（--dry，沒有輸出影片）'); sys.exit()
# 調色：預設是使用者定案的那組（曝光 +15%、高光收 10%、鮮豔度 +10%）。edl.py 可用 GRADE 換掉；不要調色：GRADE=無 python3 base.py
DEF = "curves=all='0/0 0.25/0.29 0.5/0.575 0.75/0.80 1/0.90',vibrance=intensity=0.10"
g = C.get('GRADE', DEF); g = '' if os.environ.get('GRADE') == '無' or not g else ',' + g
cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error']
for o in out: cmd += ['-ss', f"{max(0, o['in'] - 0.004):.4f}", '-t', f"{o['dur'] + 0.5:.4f}", '-i', o['file']]
fc = [f"[{i}:v]fps={FPS},trim=end_frame={o['frames']},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p[v{i}]" for i, o in enumerate(out)]
parts = ''.join(f'[v{i}]' for i in range(len(out))); n = len(out)
if tail > 0: fc.append(f"color=c=black:s={W}x{H}:r={FPS}:d={tail / FPS:.4f},format=yuv420p[vb]"); parts += '[vb]'; n += 1
fc.append(parts + f'concat=n={n}:v=1:a=0' + g + '[v]')
cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', 'work/base.mp4']
subprocess.run(cmd, check=True)
got = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', 'work/base.mp4']).split()[0])
print(f'wrote work/base.mp4：{got} 格（應為 {round(DUR * FPS)}）' + ('' if got == round(DUR * FPS) else '  ← 格數不對，不要往下做'))
