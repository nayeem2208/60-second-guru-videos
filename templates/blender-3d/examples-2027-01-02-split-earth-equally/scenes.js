// "Split equally": what if everything on Earth were split equally between 8 billion people? (fun-first explainer, 2 Jan 2027)
// The Blender render plays full frame; the 2D layer adds word-by-word captions on a dark panel (owner, 30 Dec: text must
// read on every frame), a slim top strip, number stamps, a rolling counter and LAND / GOLD answer buttons.
// No text inside the 3D (owner, 29 Dec).
const SANS = '"DM Sans", "Fira Sans", "DejaVu Sans", sans-serif';
const MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';
const BIG = '"Archivo Black", "Anton", sans-serif';
const PANEL = 'rgba(12,22,52,0.78)';
const YEL = '#FFD84D';
const ORANGE = '#FF8A1F';
const BLUE = '#1E5BD8';
const RED = '#E53935';

const plate = (s, id) => s.clip(`assets/clips/${id}.mp4`, { full: true, at: 0 });

function topStrip(s, { section, right }) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.save();
    ctx.fillStyle = PANEL; ctx.beginPath(); ctx.roundRect(40, 250, 1000, 96, 30); ctx.fill();
    ctx.font = `600 38px ${MONO}`; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(255,255,255,0.92)';
    ctx.fillText(section, 76, 298);
    const v = typeof right === 'function' ? right(s.t) : right;
    if (v) { ctx.textAlign = 'right'; ctx.fillStyle = YEL; ctx.fillText(v, 1004, 298); }
    const p = Math.min(1, s.T / s.video.duration);
    ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(76, 330, 928, 5);
    ctx.fillStyle = ORANGE; ctx.fillRect(76, 330, 928 * p, 5);
    ctx.restore();
  });
}

// word-by-word captions: the current sentence, low in the frame, key words in yellow
function captions(s, { key = [], y = 1330, size = 66 } = {}) {
  const words = s.words;
  const lines = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.?!:]$/.test(w.text) || (/,$/.test(w.text) && !/^\d/.test(w.text)) || cur.length >= 10) { lines.push(cur); cur = []; } }
  if (cur.length) lines.push(cur);
  const isKey = (t) => key.includes(t.replace(/[^\w'.,]/g, '').replace(/[.,]$/, '').toLowerCase());
  s.draw({ at: 0 }, (ctx) => {
    const t = s.t;
    let line = lines[0];
    for (const l of lines) if (l[0].start <= t + 0.06) line = l;
    if (!line) return;
    ctx.save(); ctx.font = `800 ${size}px ${SANS}`; ctx.textBaseline = 'alphabetic';
    const rows = [[]]; let wsum = 0; const sp = ctx.measureText(' ').width;
    for (const w of line) {
      const ww = ctx.measureText(w.text).width;
      if (wsum + ww > 900 && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
      rows[rows.length - 1].push([w, ww]); wsum += ww + sp;
    }
    const lh = size * 1.18; const H = rows.length * lh + 44;
    const maxW = Math.max(...rows.map((r) => r.reduce((a, [, ww]) => a + ww + sp, -sp)));
    ctx.fillStyle = PANEL; ctx.beginPath(); ctx.roundRect(540 - maxW / 2 - 36, y - size - 22, maxW + 72, H, 30); ctx.fill();
    rows.forEach((r, ri) => {
      const rw = r.reduce((a, [, ww]) => a + ww + sp, -sp);
      let x = 540 - rw / 2; const yy = y + ri * lh;
      for (const [w, ww] of r) {
        const spoken = w.start <= t + 0.02;
        const pop = spoken ? Math.min(1, (t - w.start) / 0.12) : 0;
        ctx.globalAlpha = spoken ? 0.6 + 0.4 * pop : 0.6;
        ctx.fillStyle = isKey(w.text) ? YEL : '#FFFFFF';
        ctx.fillText(w.text, x, yy - (spoken ? (1 - pop) * 8 : 0));
        x += ww + sp;
      }
    });
    ctx.restore();
  });
}

function stamp(s, text, { at, x = 540, y = 760, rot = -0.05, size = 92, dur = 99, color = ORANGE, sfx = 'thud' }) {
  s.draw({ at, box: { x, y, w: Math.min(1000, text.length * size * 0.72 + 80), h: size * 1.5 } }, (ctx, life) => {
    if (life.local > dur) return;
    const p = Math.min(1, life.local / 0.15); const k = 1.7 - 0.7 * p;
    const out = dur < 99 ? Math.max(0, Math.min(1, (dur - life.local) / 0.15)) : 1;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k); ctx.globalAlpha = p * out;
    ctx.font = `${size}px ${BIG}`; const tw = ctx.measureText(text).width;
    ctx.fillStyle = PANEL; ctx.beginPath(); ctx.roundRect(-tw / 2 - 34, -size * 0.66, tw + 68, size * 1.32, 20); ctx.fill();
    ctx.strokeStyle = color; ctx.lineWidth = 7; ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 6);
    ctx.restore();
  });
  if (sfx) s.sfx(sfx, at);
}

function counter(s, { at, to, dur = 1.2, label, x = 540, y = 760, size = 120, hide = 99, fmt = null }) {
  s.draw({ at, box: { x, y, w: 900, h: size * 2 } }, (ctx, life) => {
    if (life.local > hide) return;
    const u = Math.min(1, life.local / dur); const e = 1 - Math.pow(1 - u, 3);
    const f = fmt || ((n) => Math.round(n).toLocaleString('en-US'));
    const v = f(to * e);
    const p = Math.min(1, life.local / 0.15);
    const out = hide < 99 ? Math.max(0, Math.min(1, (hide - life.local) / 0.15)) : 1;
    ctx.save(); ctx.globalAlpha = p * out; ctx.translate(x, y);
    ctx.font = `${size}px ${BIG}`; const tw = Math.max(ctx.measureText(f(to)).width, 400);
    ctx.fillStyle = PANEL; ctx.beginPath(); ctx.roundRect(-tw / 2 - 40, -size * 0.8, tw + 80, size * 1.75, 24); ctx.fill();
    ctx.fillStyle = YEL; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(v, 0, -size * 0.05);
    ctx.font = `700 46px ${SANS}`; ctx.fillStyle = '#FFFFFF'; ctx.fillText(label, 0, size * 0.62);
    ctx.restore();
  });
}

function buttons(s, { at, labels = ['LAND', 'GOLD'], y = 1600 }) {
  const cols = ['#2E8B3A', '#C98A00'];
  labels.forEach((lab, i) => {
    const x = i === 0 ? 300 : 780;
    s.draw({ at, box: { x, y, w: 380, h: 190 } }, (ctx, life) => {
      const p = Math.min(1, Math.max(0, (life.local - i * 0.12) / 0.25));
      const k = p < 1 ? 0.4 + 0.75 * p + Math.sin(p * Math.PI) * 0.2 : 1 + Math.sin((life.local - 0.4) * 6) * 0.02;
      ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = p;
      ctx.fillStyle = 'rgba(12,22,52,0.35)'; ctx.beginPath(); ctx.roundRect(-170, -70, 340, 160, 60); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.roundRect(-170, -85, 340, 160, 60); ctx.fill();
      ctx.lineWidth = 8; ctx.strokeStyle = cols[i]; ctx.stroke();
      ctx.font = `92px ${BIG}`; ctx.fillStyle = cols[i]; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(lab, 0, 0);
      ctx.restore();
    });
  });
}

const SEC = '60 SECOND GURU';

export default {
  hook(s) {
    plate(s, 'hook');
    topStrip(s, { section: SEC, right: 'SPLIT EARTH EQUALLY' });
    captions(s, { key: ['everything', 'earth', 'equally', '8', 'billion', 'gold'] });
    s.sound('assets/sfx/chop.mp3', { at: 0.16, volume: 1.0 });
    s.short.flash(0.19, { color: '#FFFFFF', alpha: 0.4 });
    s.short.jolt(0.19, { zoom: 1.05 });
    stamp(s, 'SPLIT IT!', { at: 0.22, x: 540, y: 560, rot: -0.07, size: 110, dur: 2.0, sfx: null });
    s.sfx('whoosh', '8');
    counter(s, { at: '8', to: 8000000000, dur: 0.9, label: 'EQUAL SHARES', x: 540, y: 560, size: 100, hide: s.time('you') - s.time('8') - 0.1 });
    s.short.jolt('gold', { zoom: 1.04 });
    s.sfx('ding', s.time('gold') + 0.35);
    stamp(s, 'THAT’S IT?', { at: s.time('gold') + 0.4, x: 540, y: 560, rot: 0.05, size: 96, color: RED, sfx: null });
  },
  land(s) {
    plate(s, 'land');
    topStrip(s, { section: '// 01  LAND', right: (t) => (t < s.time('catch') ? 'YOUR PLOT' : 'THE CATCH') });
    captions(s, { key: ['land', '18,000', 'square', 'metres', 'two', 'football', 'pitches', 'catch', 'antarctica', 'coat'] });
    s.short.jolt('land', { zoom: 1.04 });
    s.sfx('pop', 'land');
    counter(s, { at: "you'd", to: 18000, dur: 1.2, label: 'SQUARE METRES EACH', x: 540, y: 560, hide: s.time('over') - s.time("you'd") - 0.1 });
    stamp(s, '2+ PITCHES', { at: 'football', x: 540, y: 560, rot: -0.05, size: 104, dur: 1.5 });
    s.sfx('whoosh', 'catch');
    stamp(s, 'ANTARCTICA', { at: 'antarctica', x: 540, y: 560, rot: 0.04, size: 100, color: '#7EC8FF', dur: 1.0 });
    s.sound('assets/sfx/wind.mp3', { at: s.time('antarctica') - 0.1, volume: 0.7 });
    s.short.jolt(s.time('coat') + 0.02, { zoom: 1.05 });
    s.sfx('pop', s.time('coat') + 0.02);
  },
  cattle(s) {
    plate(s, 'cattle');
    topStrip(s, { section: '// 02  CATTLE', right: (t) => (t < s.time('so') ? 'ALL OF THEM' : '1 COW : 5 PEOPLE') });
    captions(s, { key: ['cattle', '1.6', 'billion', 'one', 'cow', 'four', 'strangers', 'dibs', 'front'] });
    s.sfx('pop', 'cattle');
    counter(s, { at: '1.6', to: 1.6, dur: 0.6, label: 'BILLION CATTLE', x: 540, y: 560, fmt: (n) => n.toFixed(1), hide: s.time('so') - s.time('1.6') - 0.1 });
    stamp(s, '1 COW ÷ 5', { at: 'cow', x: 540, y: 560, rot: -0.05, size: 104, dur: 1.6 });
    s.sound('assets/sfx/moo.mp3', { at: s.time('strangers') + 0.05, volume: 0.9 });
    s.short.jolt(s.time('strangers') + 0.1, { zoom: 1.04 });
    stamp(s, 'DIBS!', { at: 'dibs', x: 540, y: 560, rot: 0.06, size: 120, color: BLUE });
  },
  gold(s) {
    plate(s, 'gold');
    topStrip(s, { section: '// 03  GOLD', right: (t) => (t < s.time('your') ? 'ALL OF IT' : 'YOUR SHARE') });
    captions(s, { key: ['gold', 'bar', 'coin', 'ring', 'share', '27', 'grams', 'chunky'] });
    s.sfx('whoosh', 'gold');
    s.sfx('ding', 'coin'); s.sfx('ding', 'ring#1');
    s.short.punch('your', { zoom: 1.04 });
    s.sfx('whoosh', 'your');
    stamp(s, '27 GRAMS', { at: '27', x: 540, y: 560, rot: -0.05, size: 120, color: YEL, dur: 1.9 });
    s.sfx('ding', 'one');
    stamp(s, 'ONE RING', { at: 'chunky', x: 540, y: 560, rot: 0.05, size: 104 });
  },
  ending(s) {
    plate(s, 'ending');
    topStrip(s, { section: SEC, right: 'ONE A DAY' });
    captions(s, { key: ['land', 'gold', 'keep', 'one', 'word', 'follow'] });
    buttons(s, { at: 'land' });
    s.sfx('pop', 'land');
    stamp(s, '+ FOLLOW', { at: 'follow', x: 540, y: 560, rot: -0.04, size: 84, color: BLUE });
  },
};
