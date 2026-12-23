// Mascot host style: an original cartoon host ("Guru") talks from the bottom of
// the frame; the headline builds word by word at the top with key words in
// italic serif; small UI cards, giant glitch numbers and full-colour flash
// frames carry the facts. Light grey-white grid paper, sky blue + red.

const C = {
  bg: '#F5F8FB', grid: 'rgba(19,32,46,0.06)', ink: '#13202E', muted: '#7A8794', sky: '#1E88E5', red: '#E53935',
  card: '#FFFFFF', skin: '#C68B62', skinD: '#A9714B', hair: '#1B1B1F', hood: '#1E88E5', hoodD: '#1669B5', tee: '#FFFFFF',
};
const SANS = '"DM Sans", "Fira Sans", "DejaVu Sans", sans-serif';
const SERIF = '"Instrument Serif", Georgia, serif';
const MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';
const BIG = '"Archivo Black", "Anton", sans-serif';

export function backdrop(s, { color = C.bg, grid = C.grid } = {}) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.fillStyle = color; ctx.fillRect(0, 0, s.W, s.H);
    ctx.strokeStyle = grid; ctx.lineWidth = 1.5;
    for (let x = 0; x <= s.W; x += 24) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, s.H); ctx.stroke(); }
    for (let y = 0; y <= s.H; y += 24) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(s.W, y); ctx.stroke(); }
  });
}

// Top strip: section label, running counter, progress ring.
export function topStrip(s, { section, counterLabel, counter, light = false }) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.save();
    ctx.font = `500 30px ${MONO}`; ctx.textBaseline = 'middle';
    ctx.fillStyle = light ? 'rgba(255,255,255,0.8)' : C.muted; ctx.fillText(section, 70, 300);
    if (counterLabel) {
      const v = typeof counter === 'function' ? counter(s.t) : counter;
      ctx.textAlign = 'right'; ctx.fillStyle = light ? '#FFFFFF' : C.red;
      ctx.fillText(`${counterLabel} ${v}`, 940, 300);
    }
    const p = Math.min(1, s.T / s.video.duration);
    ctx.lineWidth = 8; ctx.strokeStyle = light ? 'rgba(255,255,255,0.35)' : 'rgba(19,32,46,0.12)';
    ctx.beginPath(); ctx.arc(905, 385, 26, 0, 7); ctx.stroke();
    ctx.strokeStyle = light ? '#FFFFFF' : C.sky;
    ctx.beginPath(); ctx.arc(905, 385, 26, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); ctx.stroke();
    ctx.restore();
  });
}

// Headline that builds word by word: the current sentence, key words in italic serif.
export function headline(s, { key = [], light = false, y = 380, size = 84 } = {}) {
  const words = s.words;
  const sentences = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.?!,]$/.test(w.text)) { sentences.push(cur); cur = []; } }
  if (cur.length) sentences.push(cur);
  const isKey = (t) => key.includes(t.replace(/[^\w']/g, '').toLowerCase());
  s.draw({ at: 0 }, (ctx) => {
    const t = s.t;
    let line = sentences[0];
    for (const l of sentences) if (l[0].start <= t + 0.05) line = l;
    if (!line) return;
    ctx.save(); ctx.textBaseline = 'alphabetic';
    let x = 70, yy = y;
    for (const w of line) {
      const spoken = w.start <= t + 0.02;
      const k = isKey(w.text);
      ctx.font = k ? `italic ${size * 1.12}px ${SERIF}` : `600 ${size}px ${SANS}`;
      const ww = ctx.measureText(w.text + ' ').width;
      if (x + ww > 870) { x = 70; yy += size * 1.15; }
      // the whole sentence is there from its first word (so frame 0 reads); unspoken words are faint
      const pop = !spoken ? 0 : w === line[0] && w.start < 0.05 ? 1 : Math.min(1, (t - w.start) / 0.12);
      ctx.globalAlpha = spoken ? 0.3 + 0.7 * pop : 0.35;
      ctx.fillStyle = k ? (light ? '#FFE066' : C.red) : (light ? '#FFFFFF' : C.ink);
      ctx.fillText(w.text, x, yy + (spoken ? (1 - pop) * 10 : 0));
      x += ww;
    }
    ctx.restore();
  });
}

// A giant number with a short RGB glitch when it lands.
export function glitchNumber(s, text, { at, x = 500, y = 760, size = 190, color = C.red }) {
  s.draw({ at, box: { x, y: y - size * 0.35, w: Math.min(880, text.length * size * 0.72), h: size } }, (ctx, life) => {
    const g = Math.max(0, 1 - life.local / 0.35);
    ctx.save(); ctx.font = `${size}px ${BIG}`; ctx.textAlign = 'center';
    if (g > 0) {
      for (let k = 0; k < 4; k++) {
        const yy = y - size * 0.8 + s.rand(Math.floor(life.local * 40) + k) * size;
        ctx.save(); ctx.beginPath(); ctx.rect(0, yy, s.W, size * 0.18); ctx.clip();
        ctx.fillStyle = k % 2 ? C.sky : color; ctx.fillText(text, x + (s.rand(k + life.local * 30) - 0.5) * 60 * g, y);
        ctx.restore();
      }
    }
    ctx.globalAlpha = 1 - g * 0.6; ctx.fillStyle = color; ctx.fillText(text, x, y);
    ctx.restore();
  });
}

// A small white UI card with a mono header; body(ctx, w, h, life) draws inside.
export function card(s, { at, x, y, w, h, title, tagText }, body) {
  s.draw({ at, box: { x, y, w, h } }, (ctx, life) => {
    const p = 1 - Math.pow(1 - Math.min(1, life.local / 0.3), 3);
    ctx.save(); ctx.translate(x, y + (1 - p) * 40); ctx.globalAlpha = p; ctx.rotate(-0.02);
    ctx.fillStyle = 'rgba(19,32,46,0.10)'; ctx.beginPath(); ctx.roundRect(-w / 2 + 6, -h / 2 + 12, w, h, 18); ctx.fill();
    ctx.fillStyle = C.card; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 18); ctx.fill();
    ctx.font = `500 22px ${MONO}`; ctx.fillStyle = C.muted; ctx.textBaseline = 'middle';
    ctx.fillText(title, -w / 2 + 24, -h / 2 + 30);
    if (tagText) { ctx.textAlign = 'right'; ctx.fillText(tagText, w / 2 - 24, -h / 2 + 30); ctx.textAlign = 'left'; }
    ctx.translate(-w / 2, -h / 2);
    body(ctx, w, h, life);
    ctx.restore();
  });
}

// ---- 3D version: the Blender render plays full frame under the 2D headline layer ----
function stamp(s, text, { at, x = 520, y = 800, rot = -0.14, size = 100, color = C.red, sfx = true }) {
  s.draw({ at, box: { x, y, w: text.length * size * 0.75 + 60, h: size * 1.3 } }, (ctx, life) => {
    const p = Math.min(1, life.local / 0.15); const k = 1.8 - 0.8 * p;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k); ctx.globalAlpha = p;
    ctx.font = `${size}px ${BIG}`; const tw = ctx.measureText(text).width;
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillRect(-tw / 2 - 30, -size * 0.62, tw + 60, size * 1.24);
    ctx.strokeStyle = color; ctx.lineWidth = 9; ctx.strokeRect(-tw / 2 - 30, -size * 0.62, tw + 60, size * 1.24);
    ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 6);
    ctx.restore();
  });
  if (sfx) s.sfx('thud', at);
}
const plate = (s, id) => s.clip(`assets/clips/${id}.mp4`, { full: true, at: 0 });

export default {
  hook(s) {
    plate(s, 'hook');
    s.short.jolt('chance', { zoom: 1.03 });

    const tb = s.time('#b');
    topStrip(s, { section: '60 SECOND GURU  // 01', counterLabel: 'CAUGHT', counter: (t) => `${t < tb ? 0 : Math.min(98, Math.round((t - tb) * 70))}%` });
    headline(s, { key: ['slow', '98', 'lose'], size: 66 });
    stamp(s, 'CAUGHT', { at: 0.18, x: 720, y: 1170, rot: -0.1, size: 76 });
    s.short.flash(0.18, { color: '#FFFFFF', alpha: 0.45 });
    s.sound('assets/sfx-car-brake.mp3', { at: 0, out: 1.6, volume: 0.55 });
    s.sound('assets/sfx-impact.mp3', { at: '#b', out: 1.1, volume: 0.6 });
    s.short.flash('#b', { color: '#E53935', alpha: 0.16 });
  },
  flash(s) {
    plate(s, 'flash');
    topStrip(s, { section: '// 02 — the math', counterLabel: 'YEAR', counter: 2026, light: true });
    headline(s, { key: ['dublin', 'math'], light: true, size: 66 });
    s.sfx('whoosh', 0);
    s.sfx('pop', 'dublin');
  },
  law(s) {
    plate(s, 'law');
    s.short.jolt('voorhees', { zoom: 1.03 });
    s.short.jolt('villain', { zoom: 1.03 });
    topStrip(s, { section: '// 03 — the law', counterLabel: 'SPEED', counter: (t) => (t < s.time('#e') ? '—' : 'WALKING') });
    headline(s, { key: ['voorhees', 'walks', 'always'], size: 66 });
    stamp(s, 'STILL BEHIND YOU', { at: 'catches', x: 520, y: 1000, rot: -0.06, size: 60 });
  },
  example(s) {
    plate(s, 'example');
    s.short.jolt('ahead', { zoom: 1.03 });
    s.short.jolt('seconds#2', { zoom: 1.03 });
    s.short.jolt('slow', { zoom: 1.03 });
    s.short.jolt('first', { zoom: 1.03 });
    const tc = s.time('catches');
    topStrip(s, { section: '// 04 — the odds', counterLabel: 'LEAD', counter: (t) => (t > tc ? '0 SEC' : '5 SEC') });
    headline(s, { key: ['five', '30', '42', 'first'], size: 66 });
    s.sound('assets/sfx-impact.mp3', { at: 'chance', out: 1.1, volume: 0.5 });
    s.sfx('pop', 'five');
    s.sfx('tick', '30');
  },
  eight(s) {
    plate(s, 'eight');
    const ti = s.time('#i');
    topStrip(s, { section: '// 05 — eight lights', counterLabel: 'LIGHTS', counter: (t) => Math.max(1, Math.min(8, 1 + Math.floor((t - ti) / 0.13))), light: true });
    headline(s, { key: ['eight', '98'], light: true, size: 66 });
    for (let i = 0; i < 8; i++) s.sfx('pop', ti + i * 0.13, { gain: 0.4 });
    s.sound('assets/sfx-impact.mp3', { at: '#j', out: 1.1, volume: 0.25 });
  },
  twist(s) {
    plate(s, 'twist');
    s.short.jolt('catch', { zoom: 1.03 });
    s.short.jolt('keep', { zoom: 1.03 });
    const tl = s.time('#l');
    topStrip(s, { section: '// 06 — the catch', counterLabel: 'AVG LEAD', counter: (t) => (t > tl ? '5 SEC' : '?') });
    headline(s, { key: ['catch', 'average', 'lead', 'vanishing'], size: 66 });
    stamp(s, 'KEPT', { at: 'average', x: 820, y: 640, rot: 0.1, size: 70 });
    stamp(s, 'GONE AT RED', { at: 'vanishing', x: 520, y: 1130, rot: -0.06, size: 62 });
  },
  ending(s) {
    plate(s, 'ending');
    s.short.jolt('caught', { zoom: 1.03 });
    s.short.jolt('comment', { zoom: 1.03 });
    topStrip(s, { section: '// 07 — your turn', counterLabel: 'CAUGHT', counter: '98%' });
    headline(s, { key: ['yes', 'no', 'follow'], size: 66 });
    s.sfx('pop', 0.05);
    s.sfx('pop', '#o');
  },
};
