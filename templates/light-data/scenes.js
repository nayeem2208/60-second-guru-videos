// Light map-and-data style: white graph paper with a sky-blue grid, kinetic
// type (giant counting numbers, highlighter swipes), maps that draw in, pins,
// lower-third labels and growing bar charts. Flat sky-blue subjects.

const C = {
  bg: '#FFFFFF', grid: 'rgba(30,136,229,0.10)', sky: '#1E88E5', sky2: '#90CAF9', pale: '#E3F2FD',
  navy: '#0D2B4E', ink: '#13202E', red: '#E53935', hi: '#FFE066', land: '#DCEBF8', river: '#1E88E5',
};
const BIG = '"Anton", "Archivo Black", "DejaVu Sans Condensed", sans-serif';
const SANS = '"DM Sans", "Fira Sans", "DejaVu Sans", sans-serif';

export function paper(s) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.fillStyle = C.bg; ctx.fillRect(0, 0, s.W, s.H);
    ctx.strokeStyle = C.grid; ctx.lineWidth = 2;
    for (let x = 0; x <= s.W; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, s.H); ctx.stroke(); }
    for (let y = 0; y <= s.H; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(s.W, y); ctx.stroke(); }
  });
}

// A giant number that counts up, with a highlighter swipe behind its label.
export function bigNumber(s, { at, to, label, x = s.cx, y = 560, size = 300, color = C.navy, dur = 1.0 }) {
  s.draw({ at, box: { x, y, w: 700, h: size + 120 } }, (ctx, life) => {
    const p = Math.min(1, life.local / dur);
    const n = Math.round((1 - Math.pow(1 - p, 3)) * to);
    ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = color; ctx.font = `${size}px ${BIG}`;
    ctx.fillText(String(n), x, y + size * 0.35);
    ctx.font = `700 54px ${SANS}`;
    const w = ctx.measureText(label).width + 40;
    const hp = Math.min(1, Math.max(0, (life.local - dur * 0.6) / 0.35));
    ctx.fillStyle = C.hi; ctx.fillRect(x - w / 2, y + size * 0.42, w * hp, 70);
    ctx.fillStyle = C.ink; ctx.fillText(label, x, y + size * 0.42 + 52);
    ctx.restore();
  });
}

// A flat fish swimming left to right, centre at 0,0.
export function fish(ctx, t, { len = 520, color = C.sky } = {}) {
  const w = Math.sin(t * 6) * 0.12;
  ctx.save();
  ctx.fillStyle = 'rgba(13,43,78,0.10)'; ctx.beginPath(); ctx.ellipse(10, 20, len * 0.48, len * 0.15, 0, 0, 7); ctx.fill();
  ctx.save(); ctx.translate(-len * 0.42, 0); ctx.rotate(w);
  ctx.fillStyle = C.sky2; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-len * 0.22, -len * 0.16); ctx.lineTo(-len * 0.18, 0); ctx.lineTo(-len * 0.22, len * 0.16); ctx.closePath(); ctx.fill();
  ctx.restore();
  ctx.fillStyle = color; ctx.beginPath(); ctx.ellipse(0, 0, len * 0.46, len * 0.15, 0, 0, 7); ctx.fill();
  ctx.fillStyle = C.sky2; ctx.beginPath(); ctx.moveTo(-len * 0.1, -len * 0.14); ctx.quadraticCurveTo(len * 0.05, -len * 0.3, len * 0.15, -len * 0.13); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(len * 0.32, -len * 0.03, len * 0.03, 0, 7); ctx.fill();
  ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(len * 0.325, -len * 0.03, len * 0.016, 0, 7); ctx.fill();
  ctx.restore();
}

// Lower-third label bar that slides in.
export function lowerThird(s, text, sub, { at, x = 90, y = 1000 }) {
  s.draw({ at, box: { x: x + 300, y, w: 600, h: 110 } }, (ctx, life) => {
    const p = 1 - Math.pow(1 - Math.min(1, life.local / 0.35), 3);
    ctx.save(); ctx.globalAlpha = p; ctx.translate((1 - p) * -80, 0);
    ctx.fillStyle = C.sky; ctx.fillRect(x, y - 55, 14, 110);
    ctx.fillStyle = C.navy; ctx.font = `700 52px ${SANS}`; ctx.textBaseline = 'middle'; ctx.fillText(text, x + 34, y - 18);
    ctx.fillStyle = C.sky; ctx.font = `600 32px ${SANS}`; ctx.fillText(sub, x + 34, y + 32);
    ctx.restore();
  });
}

export default {
  hook(s) {
    s.camera(s.short.punch('years', { x: s.cx, y: 720, zoom: 1.06, hold: 0.8 }));
    paper(s);
    s.short.hook('Meet a *very* old fish', { kicker: '60 Second Guru', y: s.safe.y + 80, at: 0, style: 'plain' });
    bigNumber(s, { at: 0, to: 130, label: 'YEARS OLD', y: 770, size: 260, dur: 1.4 });
    s.draw({ at: 0, box: { x: 500, y: 1020, w: 380, h: 140 } }, (ctx) => {
      ctx.save(); ctx.translate(160 + ((s.t * 110) % 800), 1020 + Math.sin(s.t * 2) * 8); fish(ctx, s.t, { len: 340 }); ctx.restore();
    });
        s.short.jolt('old');
    s.short.sticker('Still *swimming*', { x: 800, y: 660, size: 50, rotate: 6, at: '#still' });
  },

  map(s) {
    s.camera(s.short.punch('#forty', { x: s.cx, y: 700, zoom: 1.06, hold: 0.8 }));
    paper(s);
    const tForty = s.time('#forty');
    // Montana-ish state shape and the river drawing in.
    s.draw({ at: 0, box: { x: 500, y: 560, w: 760, h: 420 } }, (ctx, life) => {
      const p = Math.min(1, life.local / 0.5);
      ctx.save(); ctx.globalAlpha = p;
      const pts = [[130, 360], [470, 360], [870, 380], [880, 760], [330, 760], [300, 650], [250, 600], [230, 520], [170, 470]];
      ctx.fillStyle = C.land; ctx.strokeStyle = C.navy; ctx.lineWidth = 5;
      ctx.beginPath(); pts.forEach(([x, y], k) => (k ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = C.navy; ctx.font = `700 40px ${SANS}`; ctx.textAlign = 'center'; ctx.fillText('MONTANA', 560, 470);
      ctx.restore();
      const r = Math.min(1, Math.max(0, (life.local - 0.4) / 1.2));
      const river = [[300, 640], [380, 600], [470, 620], [560, 580], [650, 610], [740, 570], [860, 600]];
      ctx.save(); ctx.strokeStyle = C.river; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath();
      const n = Math.max(1, Math.floor(r * (river.length - 1) * 10));
      for (let i = 0; i <= n; i++) {
        const u = i / 10, k = Math.min(river.length - 2, Math.floor(u)), f = u - k;
        const x = river[k][0] + (river[k + 1][0] - river[k][0]) * f, y = river[k][1] + (river[k + 1][1] - river[k][1]) * f;
        i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
      }
      ctx.stroke(); ctx.restore();
      if (r >= 1) {
        const b = Math.min(1, (life.local - 1.6) / 0.3);
        ctx.save(); ctx.translate(560, 580 - (1 - b) * 60); ctx.fillStyle = C.red;
        ctx.beginPath(); ctx.arc(0, -46, 26, Math.PI, 0); ctx.lineTo(0, 0); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(0, -46, 10, 0, 7); ctx.fill(); ctx.restore();
      }
    });
    s.short.jolt('lived');
    lowerThird(s, 'Missouri River', 'MONTANA, USA', { at: 'Missouri', y: 860 });
    // Bar chart: what scientists thought vs what they found.
    s.draw({ at: '#forty', box: { x: 500, y: 960, w: 700, h: 200 } }, (ctx, life) => {
      const a = Math.min(1, life.local / 0.5), b = Math.min(1, Math.max(0, (life.local - 1.1) / 0.6));
      ctx.save(); ctx.font = `700 34px ${SANS}`; ctx.textBaseline = 'middle';
      ctx.fillStyle = C.ink; ctx.fillText('THOUGHT', 150, 930); ctx.fillText('FOUND', 150, 1010);
      ctx.fillStyle = C.sky2; ctx.fillRect(330, 905, 160 * a, 50);
      ctx.fillStyle = C.sky; ctx.fillRect(330, 985, 520 * b, 50);
      ctx.fillStyle = C.navy; ctx.font = `48px ${BIG}`;
      if (a > 0.9) ctx.fillText('40', 345 + 160, 930);
      if (b > 0.9) ctx.fillText('130', 860 - 100, 1010 - 2);
      ctx.restore();
    });
    s.short.sticker('At *most*', { x: 760, y: 400, size: 70, rotate: 6, at: '#tops' });
  },
};
