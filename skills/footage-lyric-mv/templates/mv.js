// 歌詞 MV 的疊加層：只畫透明的那一層（開頭歌名、歌詞、角落標記、副歌的光點星芒、頭尾的黑幕），底片由 ffmpeg 墊在下面。
// 設定在 js/config.js（CFG）；歌詞時間在 js/data.js（timing.py 產生）；畫面結束時間在 js/edl.js（base.py 產生）。
// 這份是起點：每首歌的特效、字的進場方式可以直接改這支，但 window.capture(t) 與 window.ready 要留著（export.mjs 靠它們）。
const D = window.DATA, CFG = window.CFG, cv = document.getElementById('c'), VERT = new URLSearchParams(location.search).has('vert');
if (VERT) { cv.width = 1080; cv.height = 1920; }
const tx = cv.getContext('2d'), W = cv.width, H = cv.height;
// 畫面所在的框：橫式＝整張；直式＝黑底正中間的 1080x910
const PY = VERT ? 505 : 0, PH = VERT ? 910 : H;
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const easeOut = x => { x = Math.min(1, Math.max(0, x)); return 1 - Math.pow(1 - x, 3); }, lerp = (a, b, t) => a + (b - a) * t;
const FONT = px => `${px}px Hand`, FS = VERT ? 72 : CFG.lyricSize * H, LY = VERT ? PY + PH + 103 : CFG.lyricY * H, END = window.EDL.end;
// 夢幻特效的強度（0–1）：在 CFG.dream 的每個時間窗裡淡入淡出
const win = (a, b, t) => ss(a, a + 0.8, t) * (1 - ss(b, b + 0.9, t));
const dream = t => Math.max(0, ...(CFG.dream || []).map(([a, b]) => win(a, b, t)));
const LINES = []; D.passes.forEach(p => p.lines.forEach(l => LINES.push({ text: l.text, t: l.t, size: FS, soft: !!p.soft, hold: l.hold, cx: (!VERT && l.x ? l.x : 0.5) * W })));
// 每行什麼時候退場：下一行進來前 0.15 秒，或最後一個字之後 hold 秒（預設 2.4），取早的
LINES.forEach((l, i) => { const last = l.t[l.t.length - 1], nx = LINES[i + 1]; l.out = Math.min(nx ? nx.t[0] - 0.15 : 1e9, last + (l.hold || 2.4)); });
const rnd = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - Math.floor(x); };
function glyph(ch, x, y, sz, fill, a, dr) { // 字：先畫深色柔影（任何底色上都看得清楚），夢幻段再加粉色光暈
  tx.save(); tx.globalAlpha = a; tx.fillStyle = fill;
  tx.shadowColor = dr > 0.5 ? 'rgba(70,20,70,0.85)' : 'rgba(8,16,36,0.9)'; tx.shadowBlur = sz * 0.16; tx.shadowOffsetY = sz * 0.03; tx.fillText(ch, x, y); tx.fillText(ch, x, y);
  if (dr > 0.01) { tx.globalAlpha = a * dr; tx.shadowColor = 'rgba(255,165,215,0.95)'; tx.shadowBlur = sz * 0.42; tx.shadowOffsetY = 0; tx.fillText(ch, x, y); }
  tx.shadowColor = 'transparent'; tx.shadowBlur = 0; tx.shadowOffsetY = 0; tx.globalAlpha = a; tx.fillText(ch, x, y); tx.restore(); }
function render(t) { tx.clearRect(0, 0, W, H); tx.textBaseline = 'middle'; tx.textAlign = 'center';
  const dr = dream(t);
  // 夢幻段：往上飄的柔光點（只畫在畫面框裡）
  tx.save(); tx.beginPath(); tx.rect(0, PY, W, PH); tx.clip();
  if (dr > 0.001) for (let i = 0; i < 34; i++) { const sx = rnd(i, 1.3), sy = rnd(i, 7.7), spd = 0.018 + 0.04 * rnd(i, 3.1), r = (0.008 + 0.022 * rnd(i, 9.9)) * PH;
    const x = (sx + Math.sin(t * 0.5 + i) * 0.02) * W, y = PY + (1.08 - ((sy + t * spd) % 1) * 1.16) * PH, tw = 0.5 + 0.5 * Math.sin(t * (1.2 + 2.2 * rnd(i, 5.5)) + i * 2), pink = rnd(i, 11) > 0.5;
    const g = tx.createRadialGradient(x, y, 0, x, y, r); const c = pink ? '255,205,232' : '212,232,255';
    g.addColorStop(0, `rgba(${c},${0.62 * tw * dr})`); g.addColorStop(0.35, `rgba(${c},${0.22 * tw * dr})`); g.addColorStop(1, `rgba(${c},0)`); tx.fillStyle = g; tx.fillRect(x - r, y - r, r * 2, r * 2); }
  tx.restore();
  // 歌詞：一次一行，每個字在自己的起音那一刻浮出來；soft 的行（哼唱）整行慢慢淡入
  for (const l of LINES) { if (t < l.t[0] - 0.2 || t > l.out + 0.6) continue; const ko = ss(l.out, l.out + (l.soft ? 0.5 : 0.14), t), fo = 1 - ko, sz = l.size; tx.font = FONT(sz);
    const chars = [...l.text], ws = chars.map(ch => tx.measureText(ch).width), gap = sz * 0.07, tot = ws.reduce((a, b) => a + b, 0) + gap * (chars.length - 1), xs = []; { let x = l.cx - tot / 2; ws.forEach(w => { xs.push(x + w / 2); x += w + gap; }); }
    const y = LY - (l.soft ? 0 : ko * sz * 0.5);
    chars.forEach((ch, i) => { const k = easeOut((t - (l.t[i] - 0.05)) / (l.soft ? 0.7 : 0.16 + dr * 0.2)); if (k <= 0) return; const pop = l.soft ? 0 : Math.exp(-Math.max(0, t - l.t[i]) * 7);
      const hue = 0.5 + 0.5 * Math.sin(t * 1.3 + i * 0.9), m = (a, b) => Math.round(lerp(a, b, hue));
      const fill = dr > 0.01 ? `rgb(${m(255, 232)},${m(lerp(246, 228, dr), lerp(246, 242, dr))},${m(lerp(228, 240, dr), 255)})` : '#FFF6E4', s = 1 + pop * 0.10;
      tx.save(); tx.translate(xs[i], y + (1 - k) * sz * (l.soft ? 0.12 : 0.28) + dr * Math.sin(t * 1.7 + i * 0.8) * sz * 0.05); tx.rotate(dr * Math.sin(t * 1.1 + i * 1.7) * 0.035); tx.scale(s, s); glyph(ch, 0, 0, sz, fill, k * fo * (l.soft ? 0.92 : 1), dr); tx.restore(); });
    if (dr > 0.01) chars.forEach((ch, i) => { for (let j = 0; j < 4; j++) { const r1 = rnd(i * 3.1 + l.t[0], j + 1), r2 = rnd(i * 5.7 + l.t[0], j + 9), t0 = l.t[i] + j * 0.55 + r1 * 0.5, a = t - t0; if (a < 0 || a > 1.1) continue;
        const kk = Math.sin(Math.PI * a / 1.1), R = sz * (0.10 + 0.16 * r2) * kk, px = xs[i] + (r1 - 0.5) * sz * 1.5, py = y + (r2 - 0.5) * sz * 1.5 - a * sz * 0.25;
        tx.globalAlpha = kk * fo * dr * 0.95; tx.fillStyle = j % 2 ? '#FFE3F1' : '#E6F4FF'; tx.beginPath(); for (let q = 0; q < 8; q++) { const an = q * Math.PI / 4 + a * 0.8, rr = q % 2 ? R * 0.16 : R; tx.lineTo(px + Math.cos(an) * rr, py + Math.sin(an) * rr); } tx.closePath(); tx.fill(); } }); }
  // 開頭：歌名＋小字，壓在第一顆鏡頭的空白處，換鏡頭前收掉
  { const [o0, o1] = CFG.titleOut || [2.2, 2.6], ta = 1 - ss(o0, o1, t); if (ta > 0.001 && t > 0.3) { const sz = VERT ? 116 : H * 0.125, chars = [...(CFG.title || '')]; tx.font = FONT(sz); tx.textAlign = 'center'; tx.textBaseline = 'middle';
      const showT = chars.length && (!VERT || (CFG.vert && CFG.vert.showTitle));
      const ws = chars.map(ch => tx.measureText(ch).width), gap = sz * 0.10, tot = ws.reduce((a, b) => a + b, 0) + gap * (chars.length - 1); let x = W / 2 - tot / 2;
      if (showT) chars.forEach((ch, i) => { const k = easeOut((t - 0.4 - i * 0.07) / 0.45); if (k > 0) glyph(ch, x + ws[i] / 2, PY + PH * CFG.titleY + (1 - k) * sz * 0.22, sz, '#FFF6E4', k * ta, 0); x += ws[i] + gap; });
      const late = showT ? 1.05 : 0.5, k2 = ss(late, late + 0.45, t), s2 = VERT ? 50 : H * 0.046; if (CFG.credit && k2 > 0) { tx.font = FONT(s2); glyph(CFG.credit, W / 2, PY + PH * (showT ? CFG.creditY : Math.min(CFG.creditY, 0.33)), s2, '#FFF6E4', k2 * ta, 0); } } }
  // 角落標記
  if (CFG.mark) { const ms = VERT ? 36 : H * 0.036, mm = VERT ? 30 : W * 0.03;
    tx.textAlign = 'left'; tx.textBaseline = 'top'; tx.globalAlpha = CFG.markAlpha ?? 0.3; tx.fillStyle = '#FFFFFF'; tx.font = `700 ${ms}px "Helvetica Neue", Arial, sans-serif`; tx.fillText(CFG.mark, mm, PY + mm); }
  // 開頭從黑打開、結尾跟著音樂收黑（直式只蓋畫面與歌詞，上方標題不受影響）
  const black = Math.max(1 - ss(0, 0.5, t), ss(END - (CFG.fadeOut || 1.3), END - 0.05, t)); if (black > 0.001) { tx.globalAlpha = black; tx.fillStyle = '#000'; tx.fillRect(0, PY, W, H - PY); } tx.globalAlpha = 1;
  // 直式：上方黑底的標題，字底離畫面 78px（使用者：不要貼太近）
  if (VERT && CFG.vert && CFG.vert.top && CFG.vert.top.length) { tx.textBaseline = 'alphabetic'; tx.textAlign = 'left'; const parts = CFG.vert.top;
    const wsT = parts.map(([s2, z]) => { tx.font = `${z}px Song`; return tx.measureText(s2).width; }); let x = W / 2 - (wsT.reduce((a, b) => a + b, 0) + 8 * (parts.length - 1)) / 2;
    parts.forEach(([s2, z, c], i) => { tx.font = `${z}px Song`; tx.fillStyle = c; tx.fillText(s2, x, PY - 78 - 14); x += wsT[i] + 8; }); } }
window.capture = t => { render(t); return cv.toDataURL('image/png'); };
(async () => { const fs = [new FontFace('Hand', `url(${CFG.font})`)]; if (VERT && CFG.vert && CFG.vert.topFont) fs.push(new FontFace('Song', `url(${CFG.vert.topFont})`));
  for (const f of fs) { await f.load(); document.fonts.add(f); }
  render(+new URLSearchParams(location.search).get('t') || 0); window.ready = true; })();
