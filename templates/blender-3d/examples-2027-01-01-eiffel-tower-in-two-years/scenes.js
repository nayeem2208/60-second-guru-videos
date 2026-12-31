// "How was it built?" cinematic story format (owner, 31 Dec 2026), first video: the Eiffel Tower in two years.
// The Blender render plays full frame; the 2D layer adds word-by-word captions in the lower middle on a dark panel
// (owner, 30 Dec: text must read on every frame), a slim top strip, a few number stamps and the serif name reveal.
// No text inside the 3D (owner, 29 Dec).
const SANS = '"DM Sans", "Fira Sans", "DejaVu Sans", sans-serif';
const SERIF = '"Instrument Serif", Georgia, serif';
const MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';
const BIG = '"Archivo Black", "Anton", sans-serif';
const PANEL = 'rgba(12,22,52,0.78)';
const YEL = '#FFD84D';
const ORANGE = '#FF8A1F';

const plate = (s, id) => s.clip(`assets/clips/${id}.mp4`, { full: true, at: 0 });

// slim top strip on a dark panel: brand, section, counter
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

// word-by-word captions: the current sentence, centred low in the frame, key words in yellow
function captions(s, { key = [], y = 1330, size = 66 } = {}) {
  const words = s.words;
  const lines = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.?!,:]$/.test(w.text) || cur.length >= 10) { lines.push(cur); cur = []; } }
  if (cur.length) lines.push(cur);
  const isKey = (t) => key.includes(t.replace(/[^\w',]/g, '').replace(/,$/, '').toLowerCase());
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

// a number / label stamp on a dark plate with an orange outline (readable on any shot)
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

// a rolling counter (0 -> 18,038 pieces)
function counter(s, { at, to, dur = 1.2, label, x = 540, y = 760, size = 120, hide = 99 }) {
  s.draw({ at, box: { x, y, w: 900, h: size * 2 } }, (ctx, life) => {
    if (life.local > hide) return;
    const u = Math.min(1, life.local / dur); const e = 1 - Math.pow(1 - u, 3);
    const v = Math.round(to * e).toLocaleString('en-US');
    const p = Math.min(1, life.local / 0.15);
    ctx.save(); ctx.globalAlpha = p; ctx.translate(x, y);
    ctx.font = `${size}px ${BIG}`; const tw = Math.max(ctx.measureText(to.toLocaleString('en-US')).width, 400);
    ctx.fillStyle = PANEL; ctx.beginPath(); ctx.roundRect(-tw / 2 - 40, -size * 0.8, tw + 80, size * 1.75, 24); ctx.fill();
    ctx.fillStyle = YEL; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(v, 0, -size * 0.05);
    ctx.font = `700 46px ${SANS}`; ctx.fillStyle = '#FFFFFF'; ctx.fillText(label, 0, size * 0.62);
    ctx.restore();
  });
}

// chips that pop in one after another (the four riveters)
function chip(s, text, { at, x, y, color = ORANGE }) {
  s.draw({ at, box: { x, y, w: 320, h: 110 } }, (ctx, life) => {
    const p = Math.min(1, life.local / 0.2); const k = 0.5 + 0.5 * p + Math.sin(p * Math.PI) * 0.18;
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = p;
    ctx.font = `64px ${BIG}`; const tw = ctx.measureText(text).width;
    ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(-tw / 2 - 26, -48, tw + 52, 96, 48); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 4);
    ctx.restore();
  });
  s.sfx('pop', at);
}

// big serif title card (place/date and the final name reveal)
function title(s, text, { at, sub, y = 800, size = 150, dur = 99 }) {
  s.draw({ at, box: { x: 540, y, w: 1000, h: size * 2.2 } }, (ctx, life) => {
    if (life.local > dur) return;
    const p = Math.min(1, life.local / 0.5); const e = 1 - Math.pow(1 - p, 3);
    const out = dur < 99 ? Math.max(0, Math.min(1, (dur - life.local) / 0.3)) : 1;
    ctx.save(); ctx.globalAlpha = e * out; ctx.translate(540, y + (1 - e) * 30);
    ctx.font = `italic ${size}px ${SERIF}`; const tw = ctx.measureText(text).width;
    ctx.font = `600 40px ${MONO}`; const sw = sub ? ctx.measureText(sub).width : 0;
    const bw = Math.max(tw, sw);
    ctx.fillStyle = 'rgba(12,22,52,0.62)'; ctx.beginPath(); ctx.roundRect(-bw / 2 - 50, -size * 0.85, bw + 100, size * (sub ? 1.8 : 1.25), 28); ctx.fill();
    ctx.font = `italic ${size}px ${SERIF}`; ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, -size * 0.18);
    if (sub) { ctx.font = `600 40px ${MONO}`; ctx.fillStyle = YEL; ctx.fillText(sub, 0, size * 0.58); }
    ctx.restore();
  });
}

function buttons(s, { at, labels = ['YES', 'NO'], y = 1600 }) {
  const cols = ['#1E5BD8', '#E53935'];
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
    topStrip(s, { section: SEC, right: 'HOW WAS IT BUILT?' });
    captions(s, { key: ['tallest', 'two', 'years', 'how'] });
    s.sound('assets/sfx/clunk.mp3', { at: 0.17, volume: 1.0 });
    s.short.flash(0.2, { color: '#FFFFFF', alpha: 0.4 });
    s.short.jolt(0.2, { zoom: 1.05 });
    stamp(s, '2 YEARS?!', { at: 0.22, x: 540, y: 760, rot: -0.07, size: 110, dur: 2.2, sfx: null });
    stamp(s, "WORLD'S FAIR: 1889", { at: 'fair', x: 540, y: 940, rot: 0.04, size: 70, dur: 1.4, color: '#1E5BD8' });
    s.short.jolt('how', { zoom: 1.04 });
    s.sfx('whoosh', 'how');
  },
  plan(s) {
    plate(s, 'plan');
    topStrip(s, { section: '// 01  THE PLAN', right: (t) => (t < s.time('plan') ? 'PARIS' : 'IRON TOWER') });
    captions(s, { key: ['paris', '1887', 'iron', '300', 'metres', '18,000', 'pieces', 'pressure'] });
    title(s, 'Paris, 1887', { at: 0.05, y: 760, size: 130, dur: s.time('plan') - 0.25 });
    s.sfx('whoosh', 'plan');
    stamp(s, '300 M TALL', { at: 'metres', x: 540, y: 720, rot: -0.05, size: 96, dur: 1.4 });
    counter(s, { at: 'over', to: 18038, dur: 1.1, label: 'IRON PIECES', x: 540, y: 740, hide: s.time('no') - s.time('over') - 0.15 });
    s.sfx('pop', 'pieces');
    s.short.jolt('no', { zoom: 1.04 });
    s.sfx('pop', 'pressure');
  },
  catch(s) {
    plate(s, 'catch');
    topStrip(s, { section: '// 02  THE CATCH', right: (t) => (t < s.time('clock') ? '4 LEGS' : 'TICK TOCK') });
    captions(s, { key: ['catch', 'four', 'leaning', 'legs', 'meet', 'perfectly', 'clock', 'ticking'] });
    s.sfx('whoosh', 'catch');
    stamp(s, 'MUST MEET HERE', { at: 'meet', x: 540, y: 700, rot: -0.04, size: 76, dur: 1.5 });
    s.short.jolt('clock', { zoom: 1.05 });
    s.sfx('pop', 'clock');
  },
  kit(s) {
    plate(s, 'kit');
    topStrip(s, { section: '// 03  THE TRICK', right: (t) => (t < s.time('workshop') ? 'DRAWN FIRST' : t < s.time('site') ? 'MADE OFF-SITE' : 'A GIANT KIT') });
    captions(s, { key: ['drawn', 'tenth', 'millimetre', 'workshop', 'giant', 'kit'] });
    s.sfx('whoosh', 'so');
    stamp(s, '0.1 MM', { at: 'tenth', x: 540, y: 760, rot: -0.05, size: 120, dur: 1.6 });
    s.short.jolt('workshop', { zoom: 1.03 });
    s.sfx('whoosh', 'workshop');
    stamp(s, 'GIANT KIT', { at: 'kit', x: 540, y: 940, rot: 0.05, size: 104, dur: 1.4, sfx: null });
    s.sound('assets/sfx/clunk.mp3', { at: s.time('kit') + 0.1, volume: 0.8 });
  },
  rivets(s) {
    plate(s, 'rivets');
    topStrip(s, { section: '// 04  RIVETS', right: '4 MEN PER RIVET' });
    captions(s, { key: ['four', 'rivets', 'heats', 'holds', 'shapes', 'swings'] });
    chip(s, 'HEAT', { at: 'heats', x: 300, y: 1560, color: '#E5532B' });
    chip(s, 'HOLD', { at: 'holds', x: 780, y: 1560, color: '#1E5BD8' });
    chip(s, 'SHAPE', { at: 'shapes', x: 300, y: 1690, color: '#1E5BD8' });
    chip(s, 'SWING', { at: 'swings', x: 780, y: 1690, color: '#E5532B' });
    s.sound('assets/sfx/rivets.mp3', { at: s.time('swings') + 0.02, volume: 0.9 });
    s.short.jolt(s.time('swings') + 0.08, { zoom: 1.06 });
    s.short.flash(s.time('swings') + 0.08, { color: '#FFB347', alpha: 0.35 });
  },
  legs(s) {
    plate(s, 'legs');
    topStrip(s, { section: '// 05  THE LEGS', right: (t) => (t < s.time('sand') ? 'WOODEN TOWERS' : t < s.time('jacks') ? 'SAND BOXES' : t < s.time('cranes') ? 'JACKS' : 'CLIMBING CRANES') });
    captions(s, { key: ['wooden', 'towers', 'sand', 'boxes', 'line', 'jacks', 'centimetres', 'cranes', 'climbed', 'grew'] });
    s.sfx('whoosh', 'sand');
    s.sound('assets/sfx/clunk.mp3', { at: s.time('line') + 0.05, volume: 0.9 });
    s.short.jolt(s.time('line') + 0.05, { zoom: 1.04 });
    stamp(s, 'IN LINE', { at: s.time('line') + 0.08, x: 540, y: 760, rot: -0.05, size: 96, dur: 0.7, sfx: null });
    stamp(s, 'A FEW CM', { at: 'centimetres', x: 540, y: 760, rot: 0.05, size: 96, dur: 1.1 });
    s.sfx('whoosh', 'cranes');
  },
  reveal(s) {
    plate(s, 'reveal');
    topStrip(s, { section: '// 06  FINISHED', right: '31 MARCH 1889' });
    captions(s, { key: ['two', 'years', 'months', 'five', 'days', 'tallest', 'structure', 'world'] });
    stamp(s, '2 YRS · 2 MO · 5 DAYS', { at: 'two#1', x: 540, y: 700, rot: -0.03, size: 70, dur: s.time('eiffel') - s.time('two#1') - 0.6 });
    s.short.punch('tallest', { zoom: 1.04 });
    s.sfx('whoosh', 'tallest');
    s.short.jolt('world', { zoom: 1.03 });
    title(s, 'The Eiffel Tower', { at: s.time('eiffel') - 0.15, sub: "BUILT BY GUSTAVE EIFFEL'S COMPANY", y: 760, size: 128 });
    s.short.flash(s.time('eiffel') - 0.15, { color: '#FFFFFF', alpha: 0.3 });
    s.sfx('whoosh', 'eiffel');
  },
  ending(s) {
    plate(s, 'ending');
    topStrip(s, { section: SEC, right: 'ONE A DAY' });
    captions(s, { key: ['climb', 'yes', 'no', 'follow'] });
    buttons(s, { at: 'comment' });
    s.sfx('pop', 'comment');
    stamp(s, '+ FOLLOW', { at: 'follow', x: 540, y: 760, rot: -0.04, size: 84, color: '#1E5BD8' });
  },
};
