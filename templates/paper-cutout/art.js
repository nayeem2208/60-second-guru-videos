// Shared Svalbard sample scenes, drawn in two styles: 'drawn' (dark, glowing
// vector animation) and 'paper' (cream paper cutouts with shadows and a
// slight stop-motion jitter).

const STYLES = {
  drawn: {
    bg: '#0F2A2E', bg2: '#08181B', sea: '#123B41', land: '#1F5A54', land2: '#2B7A6F',
    ice: '#CFEFF2', snow: '#E6F6F7', mountain: '#3E8A8F', outline: '#FB7185', glow: 16,
    bear: '#F7F4EC', bearLine: '#0F2A2E', house: ['#FB7185', '#FFD666', '#7DD3FC'], text: '#ffffff', path: '#FFD666',
  },
  paper: {
    bg: '#F3EAD8', bg2: '#EADFC6', sea: '#9CC9C2', land: '#2F6B4F', land2: '#4E8B5F',
    ice: '#FFFFFF', snow: '#FFFDF7', mountain: '#7FA88A', outline: null, glow: 0,
    bear: '#FFFDF7', bearLine: '#3B3A36', house: ['#D9534F', '#E9A23B', '#3E7CB1'], text: '#2B2A27', path: '#D9534F',
  },
};

function jit(s, style, i) {
  if (style !== 'paper') return { dx: 0, dy: 0, r: 0 };
  const f = Math.floor(s.T * 8);
  return { dx: (s.rand(f * 7 + i) - 0.5) * 3, dy: (s.rand(f * 13 + i) - 0.5) * 3, r: (s.rand(f * 3 + i) - 0.5) * 0.006 };
}

// Fill a shape in the style: paper gets a soft offset shadow and jitter,
// drawn gets a glowing outline.
function shape(ctx, s, st, name, i, pathFn, fill) {
  const P = STYLES[st];
  const j = jit(s, st, i);
  ctx.save();
  ctx.translate(j.dx, j.dy);
  ctx.rotate(j.r);
  if (st === 'paper') {
    ctx.save();
    ctx.translate(6, 8);
    pathFn(ctx);
    ctx.fillStyle = 'rgba(60,45,20,0.22)';
    ctx.fill();
    ctx.restore();
  }
  pathFn(ctx);
  ctx.fillStyle = fill;
  ctx.fill();
  if (P.outline) {
    ctx.shadowColor = P.outline;
    ctx.shadowBlur = P.glow;
    ctx.strokeStyle = P.outline;
    ctx.lineWidth = 4;
    ctx.stroke();
  }
  ctx.restore();
}

function poly(pts) {
  return (ctx) => {
    ctx.beginPath();
    pts.forEach(([x, y], k) => (k ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.closePath();
  };
}

function background(s, st) {
  const P = STYLES[st];
  s.draw({ at: -1 }, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 0, s.H);
    g.addColorStop(0, P.bg);
    g.addColorStop(1, P.bg2);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, s.W, s.H);
    if (st === 'paper') {
      // paper grain
      ctx.fillStyle = 'rgba(120,90,40,0.05)';
      for (let i = 0; i < 400; i++) ctx.fillRect(s.rand(i) * s.W, s.rand(i + 999) * s.H, 2, 2);
    }
  });
}

// A polar bear facing left, walking. Origin at its feet centre.
function bear(ctx, s, st, t) {
  const P = STYLES[st];
  const step = Math.sin(t * 7);
  const body = (c) => { c.beginPath(); c.ellipse(0, -110, 130, 72, 0, 0, Math.PI * 2); };
  const legs = [[-80, 1], [-40, -1], [45, 1], [85, -1]];
  legs.forEach(([lx, ph], k) => {
    shape(ctx, s, st, 'leg', 40 + k, (c) => { c.beginPath(); c.roundRect(lx - 20 + step * ph * 10, -80, 40, 82, 14); }, P.bear);
  });
  shape(ctx, s, st, 'body', 50, body, P.bear);
  shape(ctx, s, st, 'head', 51, (c) => { c.beginPath(); c.ellipse(-150, -150 + step * 2, 52, 42, -0.2, 0, Math.PI * 2); }, P.bear);
  shape(ctx, s, st, 'ear', 52, (c) => { c.beginPath(); c.arc(-130, -192, 14, 0, Math.PI * 2); }, P.bear);
  ctx.fillStyle = P.bearLine;
  ctx.beginPath(); ctx.arc(-196, -150, 9, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.arc(-160, -162, 6, 0, Math.PI * 2); ctx.fill();
}

export function hookScene(s, st) {
  const P = STYLES[st];
  s.camera([{ at: 0, zoom: 1.0, x: s.cx, y: s.cy }, { at: 0.01, zoom: 1.0 }, { at: s.dur, zoom: 1.12, dur: s.dur }]);
  background(s, st);
  // The map: sea, the Norway coast and the islands far to the north.
  s.draw({ at: -1, box: { x: s.W / 2, y: 1050, w: s.W * 0.9, h: 800 } }, (ctx) => {
    shape(ctx, s, st, 'sea', 1, (c) => { c.beginPath(); c.roundRect(40, 640, s.W - 80, 840, 40); }, P.sea);
    shape(ctx, s, st, 'norway', 2, poly([[60, 1480], [120, 1380], [170, 1330], [230, 1300], [300, 1280], [380, 1250], [430, 1270], [500, 1240], [560, 1260], [640, 1235], [700, 1265], [700, 1480]]), P.land);
    shape(ctx, s, st, 'sv1', 3, poly([[560, 700], [640, 670], [720, 690], [790, 680], [850, 720], [830, 790], [860, 840], [800, 890], [720, 870], [650, 900], [600, 850], [620, 790], [570, 750]]), P.ice);
    shape(ctx, s, st, 'sv2', 4, poly([[880, 700], [930, 690], [960, 730], [930, 770], [890, 760]]), P.ice);
  });
  // Flight path from the mainland to the islands, drawing itself in.
  s.draw({ at: 0.1 }, (ctx) => {
    const p = s.p(0.1, 1.8, 'inOut');
    const a = [520, 1230], b = [700, 900], ctrl = [380, 1020];
    const pt = (u) => [(1 - u) ** 2 * a[0] + 2 * (1 - u) * u * ctrl[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * ctrl[1] + u * u * b[1]];
    ctx.save();
    ctx.strokeStyle = P.path;
    ctx.lineWidth = 7;
    ctx.setLineDash([18, 16]);
    ctx.beginPath();
    for (let k = 0; k <= 40; k++) { const u = (k / 40) * p; const [x, y] = pt(u); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke();
    const [x, y] = pt(p);
    ctx.setLineDash([]);
    ctx.fillStyle = P.path;
    ctx.beginPath(); ctx.arc(x, y, 14, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  });
  s.text('SVALBARD', { x: 730, y: 950, size: 46, weight: 800, color: P.text, at: 0.3 });
  s.text('NORWAY', { x: 300, y: 1300, size: 40, weight: 800, color: P.text, at: 0.3 });
  s.short.hook('No visa *needed here*', { kicker: '60 Second Guru', y: s.safe.y + 90, at: 0, style: st === 'paper' ? 'plain' : 'slab' });
  s.short.sticker('*NO* VISA', { x: 300, y: 830, size: 70, rotate: -8, at: 'visa', overlap: true });
}

export function bearScene(s, st) {
  const P = STYLES[st];
  s.camera(s.short.punch('outside', { x: 300, y: 950, zoom: 1.25, hold: 0.9 }));
  background(s, st);
  // Mountains, snow and a little town on the left.
  s.draw({ at: -1, box: { x: s.W / 2, y: 1150, w: s.W, h: 700 } }, (ctx) => {
    shape(ctx, s, st, 'm1', 10, poly([[-20, 1000], [230, 640], [480, 1000]]), P.mountain);
    shape(ctx, s, st, 'm2', 11, poly([[330, 1000], [640, 560], [950, 1000]]), P.mountain);
    shape(ctx, s, st, 'm3', 12, poly([[760, 1000], [960, 700], [1160, 1000]]), P.mountain);
    shape(ctx, s, st, 'cap', 13, poly([[640, 560], [575, 652], [610, 640], [640, 670], [672, 642], [705, 652]]), P.snow);
    shape(ctx, s, st, 'snow', 14, (c) => { c.beginPath(); c.moveTo(0, 1000); c.quadraticCurveTo(540, 940, s.W, 1010); c.lineTo(s.W, s.H); c.lineTo(0, s.H); c.closePath(); }, P.snow);
    P.house.forEach((col, k) => {
      const x = 80 + k * 95, y = 990 - k * 6;
      shape(ctx, s, st, 'h' + k, 20 + k, (c) => { c.beginPath(); c.rect(x, y - 70, 80, 70); }, col);
      shape(ctx, s, st, 'r' + k, 25 + k, poly([[x - 8, y - 70], [x + 40, y - 112], [x + 88, y - 70]]), st === 'paper' ? '#5B4636' : '#1B3A3E');
    });
  });
  s.text('TOWN', { x: 175, y: 1060, size: 40, weight: 800, color: st === 'paper' ? '#2B2A27' : '#0F2A2E', at: '#leave' });
  s.text('LEAVE TOWN →', { x: 560, y: 1090, size: 48, weight: 800, color: st === 'paper' ? '#D9534F' : '#FB7185', at: 'outside' });
  // The bear walks in from the right on "polar bears".
  s.draw({ at: 'polar', box: { x: 700, y: 1080, w: 420, h: 220 } }, (ctx, life) => {
    const x = 1240 - Math.min(1, life.local / 1.6) * 520 - life.local * 20;
    ctx.save();
    ctx.translate(x, 1180);
    bear(ctx, s, st, life.local);
    ctx.restore();
  });
  s.short.sticker('Carry a bear *deterrent*', { x: s.cx, y: s.safe.y + 200, size: 58, rotate: -4, at: 'scare' });
}
