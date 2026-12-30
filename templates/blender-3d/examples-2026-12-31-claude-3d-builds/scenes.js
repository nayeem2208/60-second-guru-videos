// Blender 3D (Claude 3D Builds, made 30 Dec for 31 Dec 2026; owner's blue references, dark text panel), 2D layer from the mascot host style: an original cartoon host ("Guru") talks from the bottom of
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
    ctx.font = `600 38px ${MONO}`; ctx.textBaseline = 'middle';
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
      ctx.globalAlpha = spoken ? 0.55 + 0.45 * pop : 0.55;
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
function stamp(s, text, { at, x = 520, y = 800, rot = -0.14, size = 100, color = C.red, sfx = true, dur = 99 }) {
  s.draw({ at, box: { x, y, w: text.length * size * 0.75 + 60, h: size * 1.3 } }, (ctx, life) => {
    if (life.local > dur) return;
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


// 2D answer buttons (the 3D has no text since 29 Dec 2026)
function buttons(s, { at, labels = ['YES', 'NO'], y = 1430 }) {
  const cols = ['#1E88E5', '#E53935'];
  labels.forEach((lab, i) => {
    const x = i === 0 ? 300 : 780;
    s.draw({ at, box: { x, y, w: 380, h: 190 } }, (ctx, life) => {
      const p = Math.min(1, Math.max(0, (life.local - i * 0.12) / 0.25));
      const k = p < 1 ? 0.4 + 0.75 * p + Math.sin(p * Math.PI) * 0.2 : 1 + Math.sin((life.local - 0.4) * 6) * 0.02;
      ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = p;
      ctx.fillStyle = 'rgba(19,32,46,0.25)'; ctx.beginPath(); ctx.roundRect(-170, -70, 340, 160, 60); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.roundRect(-170, -85, 340, 160, 60); ctx.fill();
      ctx.lineWidth = 8; ctx.strokeStyle = cols[i]; ctx.stroke();
      ctx.font = `92px ${BIG}`; ctx.fillStyle = cols[i]; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(lab, 0, 0);
      ctx.restore();
    });
  });
}
// Soft white backing behind the top strip + headline so it always reads (owner's 29 Dec note: headline over busy sky/trees)
function backing(s, { h = 310 } = {}) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.save();
    ctx.fillStyle = 'rgba(12,22,52,0.78)'; ctx.beginPath(); ctx.roundRect(36, 248, 1008, h, 34); ctx.fill();
    ctx.restore();
  });
}
// orange "!" pop marks like the owner's references
function bang(s, { at, x, y, rot = 0 }) {
  s.draw({ at, box: { x, y, w: 120, h: 140 } }, (ctx, life) => {
    const p = Math.min(1, life.local / 0.18); const k = 0.4 + 0.6 * p + Math.sin(p * Math.PI) * 0.25;
    if (life.local > 1.6) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k); ctx.fillStyle = '#FF8A1F';
    for (const [dx, a] of [[-38, -0.35], [0, 0], [38, 0.35]]) { ctx.save(); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(-9, -62); ctx.lineTo(9, -62); ctx.lineTo(5, -18); ctx.lineTo(-5, -18); ctx.closePath(); ctx.fill(); ctx.restore(); }
    ctx.restore();
  });
}
function keyword(s, { at, word = 'BUILD', y = 1480 }) {
  s.draw({ at, box: { x: 540, y, w: 720, h: 260 } }, (ctx, life) => {
    const p = Math.min(1, life.local / 0.25); const k = p < 1 ? 0.5 + 0.6 * p + Math.sin(p * Math.PI) * 0.15 : 1 + Math.sin((life.local - 0.3) * 5) * 0.02;
    ctx.save(); ctx.translate(540, y); ctx.scale(k, k); ctx.globalAlpha = p;
    ctx.fillStyle = 'rgba(12,22,52,0.35)'; ctx.beginPath(); ctx.roundRect(-330, -95, 660, 210, 70); ctx.fill();
    ctx.fillStyle = '#1E5BD8'; ctx.beginPath(); ctx.roundRect(-330, -110, 660, 210, 70); ctx.fill();
    ctx.font = `150px ${BIG}`; ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(word, 0, 0);
    ctx.restore();
  });
}
export default {
  hook(s) {
    plate(s, 'hook');
    backing(s);
    topStrip(s, { section: '60 SECOND GURU', counterLabel: 'NEW:', counter: 'CLAUDE 3D BUILDS', light: true });
    headline(s, { key: ['3d', 'software', 'doodle', 'model'], light: true, size: 66 });
    s.short.flash(0.14, { color: '#FFFFFF', alpha: 0.45 });
    s.sound('assets/build.mp3', { at: 0.1, volume: 0.9 });
    stamp(s, 'NO SKILLS NEEDED', { at: 0.2, x: 540, y: 1480, rot: -0.06, size: 70, color: '#1E5BD8', dur: 2.0 });
    bang(s, { at: 0.2, x: 300, y: 820, rot: -0.2 });
    s.short.jolt('claude', { zoom: 1.04 });
    s.sfx('pop', 'claude');
    bang(s, { at: 'doodle', x: 820, y: 760, rot: 0.3 });
    stamp(s, 'DOODLE → 3D', { at: 'doodle', x: 540, y: 1640, rot: 0.05, size: 80 });
  },
  what(s) {
    plate(s, 'what');
    backing(s);
    topStrip(s, { section: '// 02  HOW', counterLabel: 'STEP', counter: (t) => (t < s.time('describe') ? '1' : t < s.time('#e') ? '1: DESCRIBE' : '2: IT BUILDS'), light: true });
    headline(s, { key: ['3d', 'builds', 'describe', 'photo', 'sketch'], light: true, size: 66 });
    s.sfx('whoosh', '#c');
    s.short.jolt('describe', { zoom: 1.03 });
    s.sfx('pop', 'sketch');
    s.sound('assets/build.mp3', { at: s.time('#e'), volume: 0.9 });
    s.short.jolt(s.time('#e') + 0.05, { zoom: 1.05 });
    bang(s, { at: s.time('#e') + 0.3, x: 820, y: 820, rot: 0.25 });
    stamp(s, 'BUILT IN 3D', { at: s.time('#e') + 0.3, x: 540, y: 1680, rot: -0.05, size: 80, color: '#1E5BD8' });
  },
  test(s) {
    plate(s, 'test');
    backing(s);
    topStrip(s, { section: '// 03  TRY IT', counterLabel: 'TEST:', counter: (t) => (t < s.time('bend') ? 'RUNNING' : 'WEAK SPOT!'), light: true });
    headline(s, { key: ['test', 'physics', 'bend', 'snap', 'ouch'], light: true, size: 66 });
    s.short.flash('#f', { color: '#1E5BD8', alpha: 0.4 });
    s.sfx('whoosh', 'test#1');
    s.sfx('pop', 'it');
    stamp(s, 'MIGHT BEND', { at: 'bend', x: 540, y: 1480, rot: -0.06, size: 84, dur: 0.9 });
    s.short.jolt('snap', { zoom: 1.06 });
    s.sfx('thud', 'snap');
    stamp(s, 'OUCH!', { at: 'ouch', x: 560, y: 1650, rot: 0.06, size: 100 });
  },
  build(s) {
    plate(s, 'build');
    backing(s);
    topStrip(s, { section: '// 04  BUILD IT', counterLabel: '', counter: (t) => (t < s.time('download') ? 'PARTS + STEPS' : 'TO YOUR PRINTER'), light: true });
    headline(s, { key: ['parts', 'make', 'fit', 'together', 'download', 'printer'], light: true, size: 66 });
    s.sfx('whoosh', 'parts');
    s.short.jolt('parts', { zoom: 1.03 });
    s.sound('assets/build.mp3', { at: s.time('fit') + 0.2, volume: 0.8 });
    stamp(s, 'PARTS LIST', { at: 'parts', x: 540, y: 1660, rot: -0.05, size: 80, color: '#1E5BD8', dur: 3.0 });
    s.sound('assets/printer.mp3', { at: 'download', volume: 0.8 });
    s.short.jolt('download', { zoom: 1.04 });
    bang(s, { at: s.time('download') + 0.4, x: 250, y: 900, rot: -0.3 });
    bang(s, { at: s.time('download') + 0.6, x: 830, y: 900, rot: 0.3 });
  },
  catch(s) {
    plate(s, 'catch');
    backing(s);
    topStrip(s, { section: '// 05  GOOD TO KNOW', counterLabel: '', counter: 'BETA', light: true });
    headline(s, { key: ['beta', 'pro', 'max', 'ultra', 'weight', 'real', 'life'], light: true, size: 66 });
    stamp(s, 'PRO · MAX · ULTRA', { at: 'pro', x: 540, y: 1660, rot: -0.04, size: 70, color: '#1E5BD8', dur: 2.4 });
    s.short.jolt('max', { zoom: 1.03 }); s.sfx('pop', 'ultra'); s.short.jolt('holds', { zoom: 1.05 });
    s.sfx('thud', 'holds');
    stamp(s, 'TEST IT FOR REAL', { at: 'test', x: 540, y: 1660, rot: 0.05, size: 70 });
  },
  ending(s) {
    plate(s, 'ending');
    backing(s);
    topStrip(s, { section: '// 06  FREE GUIDE', counterLabel: 'COMMENT', counter: 'BUILD', light: true });
    headline(s, { key: ['build', 'free', 'guide', 'follow'], light: true, size: 66 });
    keyword(s, { at: 'build' });
    s.sfx('pop', 'build');
    s.short.jolt('build', { zoom: 1.04 });
    bang(s, { at: s.time('build') + 0.2, x: 200, y: 1240, rot: -0.3 });
    bang(s, { at: s.time('build') + 0.3, x: 880, y: 1240, rot: 0.3 });
    s.sfx('pop', '#m');
  },
};
