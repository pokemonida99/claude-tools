// 出片：疊加層（透明 PNG，一格一格畫）壓在底片上，配上歌。複製到專案根目錄用。
//   node export.mjs stills 9.6 25 …  [--vert]   → out/stills/t_xxx.jpg ＋ 每 4 張一排的 sheet_N.jpg（檢查字有沒有壓到臉、有沒有缺字）
//   node export.mjs clip <檔名> [--vert]         → out/<檔名>.mp4（重工作，放背景跑，不要同時跑別的重工作）
// 長度、格率、歌的路徑讀 work/edl.json（base.py 產生）。zsh 傳一串秒數要寫 ${=TS}，不然整串會被當成一個參數。
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(process.env.HOME + '/Public/0720/_共用套件/'); const puppeteer = require('puppeteer-core');
const ROOT = path.dirname(decodeURIComponent(new URL(import.meta.url).pathname)), OUT = path.join(ROOT, 'out');
const argv = process.argv.slice(2), vert = argv.includes('--vert'), [mode, ...args] = argv.filter(a => !a.startsWith('--'));
const E = JSON.parse(fs.readFileSync(path.join(ROOT, 'work/edl.json'))), FPS = E.fps, DUR = E.dur, [VW, VH] = vert ? [1080, 1920] : E.size;
const BASE = path.join(ROOT, vert ? 'work/base_v.mp4' : 'work/base.mp4'), ST = path.join(OUT, vert ? 'stills_v' : 'stills'); fs.mkdirSync(ST, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.otf': 'font/otf' };
const server = http.createServer((req, res) => { const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res); });
await new Promise(r => server.listen(0, r)); const port = server.address().port;
const browser = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: [`--window-size=${VW},${VH}`] });
const page = await browser.newPage(); await page.setViewport({ width: VW, height: VH }); page.on('pageerror', e => console.log('[error]', e.message));
await page.goto(`http://localhost:${port}/mv.html${vert ? '?vert' : ''}`); await page.waitForFunction('window.ready === true', { timeout: 60000 });
const frame = t => page.evaluate(t => window.capture(t).split(',')[1], t);
if (mode === 'stills') { const files = [];
  for (const a of args) { const t = +a; if (Number.isNaN(t)) { console.log('不是數字：', a, '（zsh 請用 ${=TS}）'); continue; }
    const png = path.join(ST, '_o.png'), f = path.join(ST, `t_${t.toFixed(2).padStart(6, '0')}.jpg`); fs.writeFileSync(png, Buffer.from(await frame(t), 'base64'));
    execFileSync('ffmpeg', ['-nostdin', '-y', '-v', 'error', '-ss', String(t), '-i', BASE, '-i', png, '-filter_complex', '[0][1]overlay=format=auto', '-frames:v', '1', '-q:v', '3', f]); files.push(f); }
  const per = vert ? 6 : 4, sc = vert ? '360:640' : '640:360';
  for (let i = 0; i * per < files.length; i++) { const g = files.slice(i * per, i * per + per), o = path.join(ST, `sheet_${String(i).padStart(2, '0')}.jpg`);
    if (g.length === 1) execFileSync('ffmpeg', ['-nostdin', '-y', '-v', 'error', '-i', g[0], '-vf', `scale=${sc}`, '-q:v', '4', o]);
    else execFileSync('ffmpeg', ['-nostdin', '-y', '-v', 'error', ...g.flatMap(f => ['-i', f]), '-filter_complex', g.map((_, k) => `[${k}:v]scale=${sc}[v${k}]`).join(';') + ';' + g.map((_, k) => `[v${k}]`).join('') + `hstack=inputs=${g.length}`, '-q:v', '4', o]); }
  console.log('stills', files.length, '→', ST);
} else if (mode === 'clip') { const out = path.join(OUT, (args[0] || 'mv') + '.mp4'), n = Math.round(DUR * FPS), t0 = Date.now();
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-i', BASE, '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', '-i', path.join(ROOT, E.song), '-filter_complex', '[0:v][1:v]overlay=format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-t', String(DUR), '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) { const buf = Buffer.from(await frame(i / FPS), 'base64'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 600 === 0) console.log(`frame ${i}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('wrote', out);
} else console.log('用法：node export.mjs stills <秒…> [--vert] ｜ node export.mjs clip <檔名> [--vert]');
await browser.close(); server.close();
