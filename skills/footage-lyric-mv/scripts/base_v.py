# 直式底片（1080x1920）：黑底，橫式畫面放大 150% 裁成 1080x910 放正中間（使用者定案的直式版型）。
# 剪接直接沿用橫式的 work/edl.json（先跑 base.py），這裡只決定每顆鏡頭左右裁哪一塊。
# 用法：python3 base_v.py     → work/base_v.mp4
# edl.py 裡寫 VCROP = {'S2': 0.48, 'N1': (0.40, 0.667)}：
#   鍵＝鏡頭名稱的第一個字串（'S2 遠景走在濕沙' → 'S2'）；值＝畫面中心在原片寬度的幾成（可用範圍 0.333～0.667，沒寫就是 0.5）；
#   寫兩個值＝整顆鏡頭從前者慢慢橫移到後者（人不在中間的遠景用這個把人帶進來）。
import subprocess, json, os, runpy
C = runpy.run_path('edl.py'); E = json.load(open('work/edl.json')); FPS = E['fps']; DUR = E['dur']
W, H = 1080, 1920; VH = 910; VY = (H - VH) // 2; SW = 1620; CROP = C.get('VCROP', {})
shots = [dict(s, c=CROP.get(s['name'].split()[0], 0.5)) for s in E['shots']]
total = sum(s['frames'] for s in shots); tail = round(DUR * FPS) - total
px = lambda c: max(0.0, min(SW - W, c * SW - W / 2))
DEF = "curves=all='0/0 0.25/0.29 0.5/0.575 0.75/0.80 1/0.90',vibrance=intensity=0.10"
g = C.get('GRADE', DEF); g = '' if os.environ.get('GRADE') == '無' or not g else ',' + g
cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error']
for s in shots: cmd += ['-ss', f"{max(0, s['in'] - 0.004):.4f}", '-t', f"{s['frames'] / FPS + 0.5:.4f}", '-i', s['file']]
fc = []
for i, s in enumerate(shots):
    if isinstance(s['c'], (tuple, list)):
        a, b = px(s['c'][0]), px(s['c'][1]); d = s['frames'] / FPS; p = f"clip((t-0.15)/{max(0.2, d - 0.4):.3f}\\,0\\,1)"; x = f"{a:.1f}+({b - a:.1f})*{p}*{p}*(3-2*{p})"
    else: x = f"{px(s['c']):.1f}"
    fc.append(f"[{i}:v]fps={FPS},trim=end_frame={s['frames']},setpts=PTS-STARTPTS,scale={SW}:912:flags=lanczos,crop={W}:{VH}:{x}:1,setsar=1,format=yuv420p[v{i}]")
parts = ''.join(f'[v{i}]' for i in range(len(shots))); n = len(shots)
if tail > 0: fc.append(f"color=c=black:s={W}x{VH}:r={FPS}:d={tail / FPS:.4f},format=yuv420p[vb]"); parts += '[vb]'; n += 1
fc.append(parts + f'concat=n={n}:v=1:a=0' + g + f',pad={W}:{H}:0:{VY}:black[v]')
cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', 'work/base_v.mp4']
subprocess.run(cmd, check=True); print('wrote work/base_v.mp4', total / FPS)
