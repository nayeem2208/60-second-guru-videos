// "Urban editorial poster" style for 60 Second Guru: a place reduced to flat,
// saturated color planes (warm walls, navy shadow planes, pale-blue sky
// shapes), slightly skewed hand-made geometry with imperfect edges, thin loose
// ink lines for wires, poles and details, tiny silhouette people, graphic bird
// marks, a big flat sky with hand-painted lettering. The city is the character.

export const PAL = {
  sky: '#3E9FD8', skyDeep: '#2F8CC6', cloud: '#8ACDF0', cloud2: '#B4E0F6',
  navy: '#1E2A4A', orange: '#EE7A30', orangeDark: '#C85A1E', red: '#D9472B', yellow: '#F2C230',
  yellowDark: '#C99A1E', paleBlue: '#A9D4EA', blue: '#3672B8', green: '#3E9A6A', greenDark: '#2C7350',
  gray: '#9AA3AD', grayDark: '#6F7A86', white: '#F7F4EE', snowShade: '#BFD3E2', ink: '#1A1F2B',
};

// Hand-made edge: each corner nudged a little (fixed), with a very small
// boil (3 times a second) so the poster breathes.
function wob(s, pts, id, amp = 3, boil = 0.8) {
  const f = Math.floor(s.T * 3);
  return pts.map(([x, y], i) => [
    x + (s.rand(id * 31 + i) - 0.5) * amp + (s.rand(id * 7 + i + f * 97) - 0.5) * boil,
    y + (s.rand(id * 17 + i) - 0.5) * amp + (s.rand(id * 13 + i + f * 53) - 0.5) * boil,
  ]);
}

function path(ctx, pts) {
  ctx.beginPath();
  pts.forEach(([x, y], k) => (k ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.closePath();
}

// A flat color plane with a slightly rough edge and faint painted grain.
export function plane(ctx, s, pts, color, { id = 0, grain = 0.05, strokes = 0, outline = false } = {}) {
  const p = wob(s, pts, id);
  ctx.save();
  path(ctx, p);
  ctx.fillStyle = color;
  ctx.fill();
  ctx.clip();
  const xs = p.map((q) => q[0]), ys = p.map((q) => q[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  // grain specks
  ctx.fillStyle = `rgba(255,255,255,${grain})`;
  for (let i = 0; i < (x1 - x0) * (y1 - y0) / 900; i++) ctx.fillRect(x0 + s.rand(id * 3 + i) * (x1 - x0), y0 + s.rand(id * 5 + i * 2) * (y1 - y0), 2, 2);
  // sparse vertical paint strokes (weathering)
  ctx.strokeStyle = 'rgba(0,0,0,0.10)';
  ctx.lineWidth = 3;
  for (let i = 0; i < strokes; i++) {
    const x = x0 + s.rand(id * 11 + i) * (x1 - x0), y = y0 + s.rand(id * 19 + i) * (y1 - y0);
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 2, y + 30 + s.rand(i + id) * 50); ctx.stroke();
  }
  ctx.restore();
  if (outline) {
    ctx.save(); ctx.strokeStyle = PAL.ink; ctx.lineWidth = 2.2; ctx.lineJoin = 'round'; path(ctx, p); ctx.stroke(); ctx.restore();
  }
}

// Thin loose ink line (wires, poles, frames).
export function ink(ctx, s, pts, { id = 0, w = 2.2, color = PAL.ink, sag = 0 } = {}) {
  const p = wob(s, pts, id, 2, 0.6);
  ctx.save();
  ctx.strokeStyle = color; ctx.lineWidth = w; ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(p[0][0], p[0][1]);
  for (let i = 1; i < p.length; i++) {
    const [ax, ay] = p[i - 1], [bx, by] = p[i];
    ctx.quadraticCurveTo((ax + bx) / 2, (ay + by) / 2 + sag, bx, by);
  }
  ctx.stroke();
  ctx.restore();
}

export function sky(s) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.fillStyle = PAL.sky;
    ctx.fillRect(0, 0, s.W, s.H);
    // big abstract pale-blue atmosphere shapes, drifting slowly
    const d = Math.sin(s.T * 0.4) * 12;
    plane(ctx, s, [[-60, 560 + d], [300, 470 + d], [620, 520 + d], [700, 620 + d], [380, 680 + d], [-60, 700 + d]], PAL.cloud, { id: 201 });
    plane(ctx, s, [[520, 300 - d], [900, 250 - d], [1140, 300 - d], [1140, 420 - d], [760, 440 - d], [560, 400 - d]], PAL.cloud2, { id: 202 });
    plane(ctx, s, [[700, 760 + d], [1140, 700 + d], [1140, 840 + d], [820, 860 + d]], PAL.cloud, { id: 203 });
  });
}

export function birds(ctx, s, list) {
  list.forEach(([x, y, sz], i) => {
    const flap = Math.sin(s.T * 5 + i) * sz * 0.25;
    ink(ctx, s, [[x - sz, y - flap], [x, y + sz * 0.2], [x + sz, y - flap]], { id: 300 + i, w: 3, color: PAL.white });
  });
}

// A simplified building: front wall, a skewed darker side plane, a roof plane,
// graphic windows and a door. dx skews the side plane for graphic perspective.
export function house(ctx, s, { x, base, w, h, wall, side, roof, win = PAL.navy, id = 0, roofType = 'gable', sideW = 0.32, door = true }) {
  const sw = w * sideW;
  plane(ctx, s, [[x + w, base - h], [x + w + sw, base - h - 14], [x + w + sw, base - 10], [x + w, base]], side, { id: id + 1 });
  plane(ctx, s, [[x, base - h], [x + w, base - h - 4], [x + w, base], [x, base]], wall, { id: id + 2, strokes: 6, outline: false });
  if (roofType === 'gable') {
    plane(ctx, s, [[x - 10, base - h + 2], [x + w / 2, base - h - w * 0.45], [x + w + 10, base - h - 2]], roof, { id: id + 3 });
    plane(ctx, s, [[x + w / 2, base - h - w * 0.45], [x + w + sw + 6, base - h - w * 0.45 - 10], [x + w + sw + 8, base - h - 14], [x + w + 10, base - h - 2]], PAL.navy, { id: id + 4 });
  } else {
    plane(ctx, s, [[x - 8, base - h - 18], [x + w + sw + 8, base - h - 30], [x + w + sw + 8, base - h - 8], [x - 8, base - h + 2]], roof, { id: id + 3 });
  }
  const cols = Math.max(2, Math.round(w / 70)), rows = Math.max(1, Math.round(h / 90));
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const wx = x + (w / cols) * (c + 0.5) - 14, wy = base - h + 26 + r * (h - 60) / Math.max(1, rows);
    if (door && r === rows - 1 && c === 0) continue;
    plane(ctx, s, [[wx, wy], [wx + 28, wy], [wx + 28, wy + 34], [wx, wy + 34]], s.rand(id + r * 7 + c) > 0.75 ? PAL.paleBlue : win, { id: id + 10 + r * 9 + c, grain: 0 });
  }
  if (door) plane(ctx, s, [[x + 16, base - 70], [x + 50, base - 70], [x + 50, base], [x + 16, base]], PAL.navy, { id: id + 8, grain: 0 });
}

export function pole(ctx, s, x, base, h, id) {
  ink(ctx, s, [[x, base], [x + 3, base - h]], { id, w: 4 });
  ink(ctx, s, [[x - 26, base - h + 16], [x + 30, base - h + 14]], { id: id + 1, w: 3 });
}

// Tiny silhouette person: head, blue body, two legs. Walk phase t.
export function person(ctx, s, x, base, { scale = 1, color = PAL.navy, t = 0, id = 0 } = {}) {
  const k = scale, st = Math.sin(t * 7) * 8 * k;
  ctx.save();
  ink(ctx, s, [[x - 6 * k, base - 50 * k], [x - 10 * k + st, base]], { id, w: 6 * k, color: PAL.ink });
  ink(ctx, s, [[x + 6 * k, base - 50 * k], [x + 10 * k - st, base]], { id: id + 1, w: 6 * k, color: PAL.ink });
  plane(ctx, s, [[x - 18 * k, base - 105 * k], [x + 18 * k, base - 105 * k], [x + 20 * k, base - 45 * k], [x - 20 * k, base - 45 * k]], color, { id: id + 2, grain: 0 });
  ctx.fillStyle = PAL.ink;
  ctx.beginPath(); ctx.arc(x, base - 120 * k, 14 * k, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// Snowbanks: big pale irregular forms with a couple of blue shadow planes.
export function snow(ctx, s, top, id = 400) {
  plane(ctx, s, [[-40, top + 30], [220, top - 20], [520, top + 10], [800, top - 30], [1120, top + 10], [1120, s.H + 20], [-40, s.H + 20]], PAL.white, { id, grain: 0.0 });
  plane(ctx, s, [[600, top + 40], [820, top + 5], [960, top + 60], [760, top + 110]], PAL.snowShade, { id: id + 1 });
  plane(ctx, s, [[60, top + 120], [260, top + 80], [330, top + 150], [140, top + 180]], PAL.snowShade, { id: id + 2 });
  plane(ctx, s, [[-40, top + 330], [380, top + 260], [520, top + 340], [-40, top + 420]], PAL.snowShade, { id: id + 3 });
  plane(ctx, s, [[560, top + 460], [1120, top + 380], [1120, top + 560], [700, top + 560]], PAL.paleBlue, { id: id + 4 });
  ink(ctx, s, [[-20, top + 250], [500, top + 215], [1110, top + 260]], { id: id + 5, w: 2, color: PAL.grayDark, sag: 14 });
}

// Flat-plane mountains behind the town.
export function peaks(ctx, s, base) {
  plane(ctx, s, [[-60, base], [200, base - 330], [470, base]], PAL.grayDark, { id: 501 });
  plane(ctx, s, [[200, base - 330], [300, base - 200], [470, base]], PAL.gray, { id: 502 });
  plane(ctx, s, [[330, base], [660, base - 430], [1000, base]], PAL.gray, { id: 503 });
  plane(ctx, s, [[660, base - 430], [580, base - 330], [640, base - 340], [700, base - 300], [740, base - 345]], PAL.white, { id: 504 });
  plane(ctx, s, [[780, base], [1000, base - 260], [1180, base]], PAL.grayDark, { id: 505 });
}

// Hand-painted lettering: the words drawn as several slightly offset fills so
// the edges look brushed. (The real text element is drawn on top by the scene.)
export function brushText(ctx, s, text, x, y, size, color = PAL.white) {
  ctx.save();
  ctx.font = `900 ${size}px "Space Grotesk", Inter, sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = color;
  for (let i = 0; i < 4; i++) {
    ctx.globalAlpha = 0.28;
    ctx.fillText(text, x + (s.rand(600 + i) - 0.5) * 7, y + (s.rand(700 + i) - 0.5) * 7);
  }
  ctx.restore();
}
