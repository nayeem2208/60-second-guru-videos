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
    topStrip(s, { section: '60 SECOND GURU  // 01', counterLabel: 'STOP IT?', counter: '???' });
    headline(s, { key: ['leg', 'bounce', 'stop'], size: 66 });
    stamp(s, 'WHY?', { at: 0.22, x: 540, y: 1560, rot: -0.07, size: 110 });
    s.short.flash(0.22, { color: '#FFFFFF', alpha: 0.45 });
    s.sound('assets/tap.mp3', { at: 0, volume: 0.6 });
    s.short.jolt('#b', { zoom: 1.04 });
    s.sfx('whoosh', '#b');
    s.sfx('pop', 'stop');
  },
  why(s) {
    plate(s, 'why');
    topStrip(s, { section: '// 02  THE USUAL REASON', counterLabel: 'MOOD', counter: (t) => (t < s.time('stress') ? 'BORED' : t < s.time('#d') ? 'STRESSED' : 'ALERT') });
    headline(s, { key: ['boredom', 'stress', 'alert'], size: 66 });
    s.sfx('pop', 'boredom');
    s.sfx('pop', 'stress');
    s.short.jolt('stress', { zoom: 1.03 });
    stamp(s, 'STAY ALERT', { at: 'alert', x: 540, y: 1560, rot: -0.06, size: 72, color: '#1E88E5' });
  },
  sit(s) {
    plate(s, 'sit');
    topStrip(s, { section: '// 03  INSIDE YOUR LEG', counterLabel: 'BLOOD FLOW', counter: (t) => (t < s.time('slows') ? 'NORMAL' : 'SLOWING') });
    headline(s, { key: ['weird', 'still', 'slows', 'blood'], size: 66 });
    s.short.flash('#e', { color: '#1E88E5', alpha: 0.55 });
    s.sfx('whoosh', '#e');
    s.short.jolt('#e', { zoom: 1.04 });
    s.sound('assets/heartbeat.mp3', { at: '#f', volume: 0.8 });
    stamp(s, 'SLOWER', { at: 'slows', x: 540, y: 1580, rot: -0.07, size: 90 });
  },
  test(s) {
    plate(s, 'test');
    topStrip(s, { section: '// 04  THE TEST', counterLabel: 'PEOPLE', counter: (t) => (t < s.time('eleven') ? '0' : String(Math.min(11, 1 + Math.floor((t - s.time('eleven')) / 0.06)))) });
    headline(s, { key: ['eleven', 'three', 'tapped', 'fifty', 'still'], size: 66 });
    s.sfx('pop', 'eleven');
    s.sfx('pop', 'three');
    s.sound('assets/tap.mp3', { at: '#h', volume: 0.7 });
    s.short.jolt('fifty', { zoom: 1.04 });
    s.sfx('thud', 'fifty');
    stamp(s, '3 HOURS', { at: 'hours', x: 540, y: 1580, rot: -0.06, size: 80, color: '#1E88E5' });
    stamp(s, 'STILL LEG', { at: '#i', x: 540, y: 1730, rot: -0.07, size: 72, color: '#13202E' });
  },
  result(s) {
    plate(s, 'result');
    topStrip(s, { section: '// 05  THE RESULT', counterLabel: 'ARTERY', counter: (t) => (t < s.time('worse') ? '...' : t < s.time('better') ? 'STILL: WORSE' : 'TAPPING: BETTER') });
    headline(s, { key: ['worse', 'widening', 'tapping', 'better'], size: 66 });
    stamp(s, 'WORSE', { at: 'worse', x: 330, y: 1560, rot: -0.08, size: 70 });
    s.short.jolt('worse', { zoom: 1.03 });
    s.short.jolt('widening', { zoom: 1.04 });
    s.sfx('pop', 'widening');
    s.short.jolt('tapping', { zoom: 1.03 });
    s.sfx('whoosh', 'tapping');
    s.sound('assets/heartbeat.mp3', { at: 'better', volume: 0.7 });
    s.short.flash('better', { color: '#FFFFFF', alpha: 0.4 });
    stamp(s, 'BETTER', { at: 'better', x: 760, y: 1640, rot: -0.06, size: 70, color: '#1E88E5' });
    s.short.jolt('better', { zoom: 1.05 });
  },
  ending(s) {
    plate(s, 'ending');
    topStrip(s, { section: '// 06  YOUR TURN', counterLabel: 'COMMENT', counter: 'YES / NO' });
    headline(s, { key: ["don't", 'stop', 'walk', 'bounce', 'yes', 'no', 'follow'], size: 66 });
    stamp(s, "DON'T STOP", { at: 'stop', x: 540, y: 1580, rot: -0.07, size: 80, color: '#1E88E5' });
    s.short.jolt('stop', { zoom: 1.04 });
    s.sfx('pop', '#m');
    s.sound('assets/tap.mp3', { at: '#m', volume: 0.4 });
    s.short.jolt('yes', { zoom: 1.03 });
    s.sfx('pop', '#n');
  },
};
