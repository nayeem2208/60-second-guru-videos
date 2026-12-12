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

// The host, "Guru": an original character (curly hair, round glasses-free face,
// sky-blue hoodie with a "60" badge), drawn from the waist up at the bottom.
// pose: 'talk' | 'shock' | 'point' | 'facepalm' | 'shrug'. Mouth moves with the words.
export function host(s, { pose = 'talk', x = 540, enter = true, key } = {}) {
  const poseOf = pose;
  s.draw({ at: -1, box: { x, y: 1560, w: 560, h: 720 } }, (ctx) => {
    const t = s.t;
    const pose = typeof poseOf === 'function' ? poseOf(t) : poseOf;
    const talking = s.words.some((w) => t >= w.start && t <= w.end);
    const mouth = talking ? 0.5 + 0.5 * Math.abs(Math.sin(t * 22)) : 0.15;
    const blink = ((t + 1.4) % 3.1) < 0.12;
    const up = enter ? Math.min(1, t / 0.22) : 1;
    const bob = Math.sin(t * 3) * 6;
    ctx.save(); ctx.translate(x, 1340 + (1 - up) * 300 + bob);
    // body
    ctx.fillStyle = C.hood; ctx.beginPath(); ctx.moveTo(-260, 600); ctx.quadraticCurveTo(-250, 170, 0, 160); ctx.quadraticCurveTo(250, 170, 260, 600); ctx.closePath(); ctx.fill();
    ctx.fillStyle = C.tee; ctx.beginPath(); ctx.moveTo(-70, 165); ctx.lineTo(70, 165); ctx.lineTo(40, 330); ctx.lineTo(-40, 330); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = C.hoodD; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-40, 190); ctx.lineTo(-48, 300); ctx.moveTo(40, 190); ctx.lineTo(48, 300); ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(150, 300, 34, 0, 7); ctx.fill();
    ctx.fillStyle = C.hood; ctx.font = `800 30px ${SANS}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('60', 150, 302);
    // neck + head
    ctx.fillStyle = C.skinD; ctx.fillRect(-40, 110, 80, 70);
    ctx.fillStyle = C.skin; ctx.beginPath(); ctx.ellipse(0, 10, 125, 140, 0, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(-125, 20, 22, 34, 0, 0, 7); ctx.ellipse(125, 20, 22, 34, 0, 0, 7); ctx.fill();
    // curly hair
    ctx.fillStyle = C.hair;
    for (let k = 0; k < 11; k++) { const a = Math.PI * (1.02 + k * 0.096); ctx.beginPath(); ctx.arc(Math.cos(a) * 120, -40 + Math.sin(a) * 120, 46, 0, 7); ctx.fill(); }
    ctx.beginPath(); ctx.ellipse(0, -95, 120, 60, 0, 0, 7); ctx.fill();
    // brows + eyes
    const brow = pose === 'shock' ? -18 : pose === 'facepalm' ? 6 : 0;
    ctx.strokeStyle = C.hair; ctx.lineWidth = 11; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-72, -30 + brow); ctx.lineTo(-28, -36 + brow); ctx.moveTo(28, -36 + brow); ctx.lineTo(72, -30 + brow); ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    const eh = blink ? 3 : pose === 'shock' ? 26 : 20;
    ctx.beginPath(); ctx.ellipse(-48, 4, 22, eh, 0, 0, 7); ctx.ellipse(48, 4, 22, eh, 0, 0, 7); ctx.fill();
    if (!blink) { ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(-44, 6, 10, 0, 7); ctx.arc(52, 6, 10, 0, 7); ctx.fill(); }
    // nose + mouth
    ctx.strokeStyle = C.skinD; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(0, 20); ctx.quadraticCurveTo(-12, 50, 4, 56); ctx.stroke();
    ctx.fillStyle = '#5B2A22';
    if (pose === 'shock') { ctx.beginPath(); ctx.ellipse(0, 92, 26, 34 * (0.7 + 0.3 * mouth), 0, 0, 7); ctx.fill(); }
    else { ctx.beginPath(); ctx.ellipse(0, 88, 40, 8 + 22 * mouth, 0, 0, Math.PI); ctx.fill(); }
    // arms by pose
    const arm = (sx, sy, ex, ey, hx, hy) => {
      ctx.strokeStyle = C.hood; ctx.lineWidth = 64; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy); ctx.stroke();
      ctx.fillStyle = C.skin; ctx.beginPath(); ctx.arc(hx, hy, 36, 0, 7); ctx.fill();
    };
    const wav = Math.sin(t * 6) * 12;
    if (pose === 'shock') { arm(-200, 260, -250, 120, -175, -10 + wav); arm(200, 260, 250, 120, 175, -10 - wav); }
    else if (pose === 'point') { arm(200, 260, 290, 120, 330, -120 + wav); ctx.fillStyle = C.skin; ctx.beginPath(); ctx.roundRect(318, -230 + wav, 24, 90, 12); ctx.fill(); }
    else if (pose === 'facepalm') { arm(200, 260, 170, 140, 60, 0); }
    else if (pose === 'shrug') { arm(-200, 260, -300, 230, -330, 120 + wav); arm(200, 260, 300, 230, 330, 120 - wav); }
    else { arm(200, 260, 300, 240, 300, 120 + Math.sin(t * 4) * 30); }
    ctx.restore();
  });
}

export default {
  hook(s) {
    s.camera(s.short.punch('total', { x: 500, y: 760, zoom: 1.06, hold: 0.7 }));
    backdrop(s);
    s.short.jolt(0.05, { zoom: 1.04 });
    topStrip(s, { section: '60 SECOND GURU  // 01', counterLabel: 'COUNTRIES', counter: (t) => (t < s.time('#b') ? 0 : Math.min(150, Math.round((t - s.time('#b')) * 160))) });
    headline(s, { key: ['failure', '150'] });
    host(s, { pose: 'shock', enter: false });
    // first second: a big red FAILED stamp slams over a lab card
    card(s, { at: -1, x: 500, y: 770, w: 780, h: 340, title: '// lab test · 1968', tagText: '3M' }, (ctx, w, h) => {
      ctx.font = `600 42px ${SANS}`; ctx.fillStyle = C.ink; ctx.textBaseline = 'middle';
      ctx.fillText('Strength', 34, 120); ctx.fillText('Sticks to paper', 34, 200); ctx.fillText('Peels off', 34, 280);
      ctx.fillStyle = 'rgba(19,32,46,0.08)'; ctx.fillRect(400, 102, 340, 36);
      ctx.fillStyle = C.red; ctx.fillRect(400, 102, 340 * 0.12, 36);
      ctx.fillStyle = C.sky; ctx.fillText('yes', 400, 200); ctx.fillText('yes, clean', 400, 280);
    });
    s.draw({ at: 0.12, box: { x: 520, y: 790, w: 520, h: 150 } }, (ctx, life) => {
      const p = Math.min(1, life.local / 0.15); const k = 1.8 - 0.8 * p;
      ctx.save(); ctx.translate(520, 790); ctx.rotate(-0.14); ctx.scale(k, k); ctx.globalAlpha = p;
      ctx.strokeStyle = C.red; ctx.lineWidth = 9; ctx.strokeRect(-230, -62, 460, 124);
      ctx.fillStyle = C.red; ctx.font = `100px ${BIG}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('FAILED', 0, 6);
      ctx.restore();
    });
    s.sfx('thud', 0.12);
    s.short.flash('#b', { color: '#1E88E5', alpha: 0.25 });
    glitchNumber(s, '150', { at: 'countries', y: 1110, size: 210 });
  },

  flash(s) {
    backdrop(s, { color: C.sky, grid: 'rgba(255,255,255,0.10)' });
    s.short.flash(0, { color: '#FFFFFF', alpha: 0.5 });
    topStrip(s, { section: '// 02 — origin', counterLabel: 'YEAR', counter: 1968, light: true });
    headline(s, { key: ['1968'], light: true });
    glitchNumber(s, '1968', { at: '1968', y: 900, size: 230, color: '#FFFFFF' });
    host(s, { pose: 'point', enter: false });
  },

  story(s) {
    s.camera([...s.short.punch('strong', { x: 500, y: 760, zoom: 1.06, hold: 0.6 }), ...s.short.punch('barely', { x: 500, y: 760, zoom: 1.08, hold: 0.6 })]);
    backdrop(s);
    topStrip(s, { section: '// 03 — the glue', counterLabel: 'BUYERS', counter: 0 });
    headline(s, { key: ['strong', 'barely', 'nobody', 'five'] });
    const tE = s.time('#e'), tF = s.time('#f');
    host(s, { pose: (t) => (t > tF + 0.8 ? 'shrug' : t > tE ? 'facepalm' : 'talk'), enter: false });
    card(s, { at: '#d', x: 500, y: 780, w: 800, h: 300, title: '// goal', tagText: '3M lab' }, (ctx, w, h, life) => {
      const t = s.t;
      let lvl = Math.min(1, life.local / 0.7);
      if (t > tE) lvl = Math.max(0.08, 1 - (t - tE) / 0.5);
      ctx.font = `700 56px ${SANS}`; ctx.fillStyle = C.ink; ctx.textBaseline = 'middle';
      ctx.fillText(t > tE ? 'Barely sticks' : 'Super strong glue', 30, 105);
      ctx.fillStyle = 'rgba(19,32,46,0.08)'; ctx.beginPath(); ctx.roundRect(30, 170, w - 60, 44, 22); ctx.fill();
      ctx.fillStyle = t > tE ? C.red : C.sky; ctx.beginPath(); ctx.roundRect(30, 170, (w - 60) * lvl, 44, 22); ctx.fill();
    });
    s.short.jolt('#e');
    glitchNumber(s, '5 YEARS', { at: 'five', y: 1110, size: 140 });
  },
};
