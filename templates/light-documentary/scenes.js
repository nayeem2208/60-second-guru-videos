// Light documentary sample: white and sky-blue stage, soft spotlight, flat
// small-headed figures, serif titles, red rubber stamps, split screen and
// word-by-word serif subtitles (drawn here, captions are off).

const C = {
  top: '#FFFFFF', bottom: '#CFE7F8', dot: 'rgba(31,78,121,0.07)', beam: 'rgba(255,255,255,0.75)',
  floor: '#B7DAF2', ring: '#E04B3C', navy: '#1F3A5F', ink: '#1C2B3A', sky: '#5AA9E6',
  red: '#D7392B', skin: '#C98E66', coat: '#FFFFFF', shirt: '#9FCBEA', pants: '#2C4A6E', gray: '#9AB0C4',
};
const SERIF = '"Instrument Serif", Georgia, serif';

function stage(s, { dim = 0, beamX = 540 } = {}) {
  s.draw({ at: -1 }, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 0, s.H);
    g.addColorStop(0, C.top); g.addColorStop(1, C.bottom);
    ctx.fillStyle = g; ctx.fillRect(0, 0, s.W, s.H);
    // halftone dots, denser toward the bottom
    for (let y = 30; y < s.H; y += 34) {
      for (let x = (y / 34) % 2 ? 17 : 0; x < s.W; x += 34) {
        const r = 2 + 5 * (y / s.H);
        ctx.fillStyle = C.dot; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
      }
    }
    // spotlight beam from the top
    const bg = ctx.createLinearGradient(0, 0, 0, 1300);
    bg.addColorStop(0, 'rgba(255,255,255,0.95)'); bg.addColorStop(1, 'rgba(255,255,255,0.15)');
    ctx.fillStyle = bg;
    ctx.beginPath(); ctx.moveTo(beamX - 90, 0); ctx.lineTo(beamX + 90, 0); ctx.lineTo(beamX + 330, 1300); ctx.lineTo(beamX - 330, 1300); ctx.closePath(); ctx.fill();
    // floor disc with a thin red ring
    ctx.fillStyle = C.floor; ctx.beginPath(); ctx.ellipse(beamX, 1300, 360, 76, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = C.ring; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(beamX, 1300, 210, 40, 0, 0, 7); ctx.stroke();
    if (dim) { ctx.fillStyle = `rgba(90,169,230,${dim})`; ctx.fillRect(0, 0, s.W, s.H); }
  });
}

// Flat, small-headed figure, feet at 0,0, about 560 px tall.
function figure(ctx, { coat = C.coat, shirt = C.shirt, pants = C.pants, robe = false, sway = 0 } = {}) {
  ctx.save();
  ctx.rotate(sway);
  ctx.fillStyle = 'rgba(31,58,95,0.12)'; ctx.beginPath(); ctx.ellipse(0, 4, 120, 18, 0, 0, 7); ctx.fill();
  ctx.fillStyle = C.ink; ctx.fillRect(-58, -12, 50, 14); ctx.fillRect(10, -12, 50, 14);
  if (!robe) { ctx.fillStyle = pants; ctx.fillRect(-52, -210, 44, 200); ctx.fillRect(8, -210, 44, 200); }
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.roundRect(-70, -440, 140, 240, 30); ctx.fill();
  ctx.fillStyle = coat;
  ctx.strokeStyle = 'rgba(31,58,95,0.18)'; ctx.lineWidth = 3;
  ctx.beginPath();
  if (robe) { ctx.moveTo(-80, -440); ctx.lineTo(80, -440); ctx.lineTo(110, -10); ctx.lineTo(-110, -10); }
  else { ctx.moveTo(-90, -440); ctx.lineTo(-20, -440); ctx.lineTo(-20, -190); ctx.lineTo(-100, -190); ctx.closePath(); ctx.moveTo(90, -440); ctx.lineTo(20, -440); ctx.lineTo(20, -190); ctx.lineTo(100, -190); }
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = coat; ctx.beginPath(); ctx.roundRect(-118, -430, 40, 210, 20); ctx.roundRect(78, -430, 40, 210, 20); ctx.fill(); ctx.stroke();
  ctx.fillStyle = C.skin; ctx.beginPath(); ctx.arc(-98, -212, 20, 0, 7); ctx.arc(98, -212, 20, 0, 7); ctx.fill();
  ctx.fillRect(-16, -470, 32, 34);
  ctx.beginPath(); ctx.ellipse(0, -520, 48, 56, 0, 0, 7); ctx.fill();
  ctx.fillStyle = C.ink; ctx.beginPath(); ctx.ellipse(0, -556, 50, 26, 0, Math.PI, 0); ctx.fill();
  ctx.beginPath(); ctx.arc(-16, -518, 5, 0, 7); ctx.arc(16, -518, 5, 0, 7); ctx.fill();
  ctx.restore();
}

function stamp(s, text, { x, y, rot = -6, at, size = 52, color = C.red }) {
  s.draw({ at, box: { x, y, w: text.length * size * 0.62 + 50, h: size * 1.5 } }, (ctx, life) => {
    const p = Math.min(1, life.local / 0.18);
    const k = 1.6 - 0.6 * p;
    ctx.save(); ctx.translate(x, y); ctx.rotate((rot * Math.PI) / 180); ctx.scale(k, k);
    ctx.globalAlpha = 0.25 + 0.75 * p;
    ctx.font = `700 ${size}px "Oswald", "Archivo Black", "DejaVu Sans Condensed", sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const w = ctx.measureText(text).width + 40, h = size * 1.3;
    ctx.strokeStyle = color; ctx.lineWidth = 5; ctx.strokeRect(-w / 2, -h / 2, w, h);
    ctx.lineWidth = 2; ctx.strokeRect(-w / 2 + 7, -h / 2 + 7, w - 14, h - 14);
    ctx.fillStyle = color; ctx.fillText(text, 0, 3);
    ctx.restore();
  });
  s.sfx('thud', at, { gain: 0.6 });
}

// Word-by-word serif subtitles: the current sentence, spoken words dark.
function subtitles(s) {
  const words = s.words;
  const lines = [];
  let cur = [];
  for (const w of words) { cur.push(w); if (/[.?!]$/.test(w.text) || cur.length >= 7) { lines.push(cur); cur = []; } }
  if (cur.length) lines.push(cur);
  s.draw({ at: 0 }, (ctx) => {
    const t = s.t;
    let line = lines[0];
    for (const l of lines) if (l[0].start <= t + 0.05) line = l;
    if (!line) return;
    ctx.save();
    ctx.font = `italic 70px ${SERIF}`;
    ctx.textBaseline = 'middle';
    const parts = line.map((w) => w.text);
    const widths = parts.map((p) => ctx.measureText(p + ' ').width);
    const total = widths.reduce((a, b) => a + b, 0);
    let x = s.cx - total / 2;
    line.forEach((w, i) => {
      ctx.fillStyle = w.start <= t ? C.ink : 'rgba(28,43,58,0.28)';
      ctx.shadowColor = 'rgba(255,255,255,0.95)'; ctx.shadowBlur = 18; ctx.fillText(parts[i], x, 1455);
      x += widths[i];
    });
    ctx.restore();
  });
}

function counter(s, { at, to, label, x = s.cx, y = 470 }) {
  s.draw({ at, box: { x, y: y + 30, w: 260, h: 300 } }, (ctx, life) => {
    const n = Math.round(Math.min(1, life.local / 0.9) * to);
    ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = C.navy; ctx.font = `190px ${SERIF}`; ctx.fillText(String(n), x, y);
    ctx.font = `600 46px "DejaVu Sans", sans-serif`; ctx.fillStyle = C.sky;
    ctx.fillText(label.split('').join(' '), x, y + 110);
    ctx.restore();
  });
}

function tag(ctx, text, x, y) {
  ctx.save(); ctx.font = `600 30px "DejaVu Sans", sans-serif`; ctx.textAlign = 'center';
  ctx.fillStyle = C.navy; ctx.fillText(text.split('').join(' '), x, y); ctx.restore();
}

export default {
  hook(s) {
    s.camera([{ at: 0, zoom: 1.0, x: s.cx, y: 700 }, { at: 0.01, zoom: 1.0 }, { at: s.dur, zoom: 1.06, dur: s.dur }]);
    stage(s);
    s.draw({ at: -1, box: { x: 540, y: 1000, w: 300, h: 660 } }, (ctx) => {
      ctx.save(); ctx.translate(540, 1300); ctx.scale(1.15, 1.15);
      figure(ctx, { sway: Math.sin(s.t * 2) * 0.01 });
      // a jar of glue in his hand
      ctx.fillStyle = C.sky; ctx.beginPath(); ctx.roundRect(70, -260, 60, 80, 10); ctx.fill();
      ctx.fillStyle = C.navy; ctx.fillRect(66, -272, 68, 16);
      tag(ctx, 'SPENCER SILVER · 3M', 0, 52);
      ctx.restore();
    });
    s.short.hook('Nobody wanted *it*', { kicker: '60 Second Guru', y: s.safe.y + 80, at: 0, style: 'plain' });
    counter(s, { at: 0.05, to: 5, label: 'YEARS', x: 215, y: 720 });
    stamp(s, 'NO USE', { x: 830, y: 720, rot: -8, at: 'Nobody' });
    stamp(s, 'REJECTED', { x: 830, y: 860, rot: 6, at: 'wanted' });
    stamp(s, 'NEXT', { x: 230, y: 980, rot: 4, at: 'glue' });
    subtitles(s);
  },

  weak(s) {
    s.camera([]);
    s.short.flash('peeled', { color: '#CFE7F8', alpha: 0.5 });
    s.sfx('whoosh', 'peeled');
    stage(s, { beamX: 300 });
    const tPeel = s.time('#peel');
    // Split screen: what he wanted vs what he made.
    s.draw({ at: '#weak', box: { x: 815, y: 700, w: 530, h: 1000 } }, (ctx, life) => {
      const p = Math.min(1, life.local / 0.4);
      ctx.save();
      ctx.fillStyle = 'rgba(215,57,43,0.10)'; ctx.fillRect(1080 - 530 * p, 0, 530, 1920);
      ctx.fillStyle = '#E0A93B'; ctx.fillRect(1080 - 530 * p, 0, 4, 1920);
      ctx.restore();
    });
    s.draw({ at: -1, box: { x: 300, y: 1000, w: 300, h: 640 } }, (ctx) => {
      ctx.save(); ctx.translate(300, 1300); ctx.scale(1.1, 1.1); figure(ctx, {}); ctx.restore();
    });
    s.text('WANTED', { x: 300, y: 380, size: 50, weight: 700, color: C.navy, at: 0 });
    s.text('STRONG', { x: 300, y: 470, size: 96, font: 'display', color: C.navy, at: 0.2 });
    s.text('GOT', { x: 815, y: 380, size: 50, weight: 700, color: C.red, at: '#weak' });
    s.text('WEAK', { x: 815, y: 470, size: 96, font: 'display', color: C.red, at: '#weak' });
    // A sheet held by his glue, peeling off the wall.
    s.draw({ at: '#weak', box: { x: 815, y: 800, w: 330, h: 330 } }, (ctx) => {
      const pe = s.t > tPeel ? Math.min(1, (s.t - tPeel) / 0.8) : 0;
      ctx.save();
      ctx.translate(815, 680 + pe * pe * 220);
      ctx.rotate(pe * 0.45);
      ctx.fillStyle = 'rgba(31,58,95,0.12)'; ctx.fillRect(-135, -125, 290, 290);
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-145, -140, 290, 290);
      ctx.fillStyle = 'rgba(90,169,230,0.25)'; ctx.fillRect(-145, -140, 290, 40);
      ctx.strokeStyle = 'rgba(28,43,58,0.25)'; ctx.lineWidth = 4;
      for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(-110, -60 + k * 50); ctx.lineTo(110, -60 + k * 50); ctx.stroke(); }
      ctx.restore();
    });
    stamp(s, 'FAILURE', { x: 815, y: 1000, rot: -7, at: '#fail', size: 64 });
    subtitles(s);
  },

  turn(s) {
    s.camera(s.short.punch('#lost', { x: s.cx, y: 800, zoom: 1.08, hold: 0.8 }));
    stage(s, { dim: 0.12 });
    const tLost = s.time('#lost');
    s.draw({ at: -1, box: { x: 540, y: 1000, w: 300, h: 660 } }, (ctx) => {
      ctx.save(); ctx.translate(540, 1300); ctx.scale(1.15, 1.15);
      figure(ctx, { coat: C.navy, shirt: '#FFFFFF', robe: true, sway: Math.sin(s.t * 1.5) * 0.015 });
      // open hymn book
      ctx.fillStyle = '#7A2E2E'; ctx.fillRect(-90, -300, 180, 110);
      ctx.fillStyle = '#FFFDF7'; ctx.fillRect(-82, -294, 80, 98); ctx.fillRect(2, -294, 80, 98);
      tag(ctx, 'ART FRY · CHOIR', 0, 52);
      ctx.restore();
    });
    // the bookmark slipping out and falling
    s.draw({ at: '#lost', box: { x: 600, y: 950, w: 200, h: 300 } }, (ctx, life) => {
      const u = Math.min(1, life.local / 1.2);
      ctx.save(); ctx.translate(560 + Math.sin(u * 8) * 40 * u, 960 + u * u * 300); ctx.rotate(u * 2.2);
      ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = 'rgba(31,58,95,0.3)'; ctx.lineWidth = 3;
      ctx.fillRect(-18, -50, 36, 100); ctx.strokeRect(-18, -50, 36, 100); ctx.restore();
    });
    s.draw({ at: tLost + 0.4, box: { x: 800, y: 640, w: 120, h: 180 } }, (ctx, life) => {
      const p = Math.min(1, life.local / 0.25);
      ctx.save(); ctx.translate(800, 640); ctx.scale(0.6 + 0.4 * p, 0.6 + 0.4 * p);
      ctx.fillStyle = C.red; ctx.font = `200px ${SERIF}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('?', 0, 0); ctx.restore();
    });
    s.text('THE CHOIR', { x: s.cx, y: 420, size: 110, font: 'display', color: C.navy, at: 0 });
    subtitles(s);
  },
};
