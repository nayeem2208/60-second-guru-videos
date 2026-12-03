// "Rough character sketch" style for 60 Second Guru: hand-drawn ink and pencil
// contours drawn twice with jitter (visible construction strokes), loose
// diagonal hatching, muted earthy flat colors with uneven tone, chunky
// caricature characters, flat dusty blue-gray background. Lines "boil"
// (re-jitter) 6 times a second so still drawings feel alive.

export const PAL = {
  bg: '#8FA1A8', bg2: '#7F9299', ink: '#2A211D', inkSoft: 'rgba(42,33,29,0.45)',
  skin: '#DDAE8A', skinShade: '#B9785E', cheek: '#C9826B',
  coat: '#6E8A85', coatShade: '#56706C', scarf: '#2F4766', scarfStripe: '#1E2F47',
  pants: '#8A6A4F', boots: '#4A3428', mitt: '#8E4A3E', hat: '#B08A3E', hatShade: '#8C6C2E',
  hair: '#3A2E28', snow: '#E6E1D5', snowShade: '#C9C4B8', mountain: '#7A8B92', mountainShade: '#66767D',
  bear: '#E9E2D0', bearShade: '#C8BFA8', paper: '#EFE9DC', accent: '#A4553E',
};

// ---- small geometry helpers ----------------------------------------------

export function ellipsePts(cx, cy, rx, ry, n = 30, wobble = 0.03, seed = 1, rot = 0) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const w = 1 + Math.sin(a * 3 + seed) * wobble + Math.sin(a * 5 + seed * 2) * wobble * 0.6;
    const x = Math.cos(a) * rx * w, y = Math.sin(a) * ry * w;
    pts.push([cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)]);
  }
  return pts;
}

// Adds points along each edge so a straight edge wobbles when jittered.
export function sub(pts, n = 4, closed = true) {
  const out = [];
  const m = closed ? pts.length : pts.length - 1;
  for (let i = 0; i < m; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length];
    for (let k = 0; k < n; k++) out.push([x0 + ((x1 - x0) * k) / n, y0 + ((y1 - y0) * k) / n]);
  }
  if (!closed) out.push(pts[pts.length - 1]);
  return out;
}

function trace(ctx, pts, closed) {
  ctx.beginPath();
  pts.forEach(([x, y], k) => (k ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  if (closed) ctx.closePath();
}

// ---- the three textures ---------------------------------------------------

// 1. Line texture: the contour drawn twice, each pass jittered, with uneven
// width and a little overshoot, in dark brown-black ink.
export function rough(ctx, s, pts, { closed = true, id = 0, w = 4, color = PAL.ink, amp = 2.2, k = 1 } = {}) {
  const f = Math.floor(s.T * 6);
  for (let pass = 0; pass < 2; pass++) {
    const a = amp * (pass + 1) / k;
    const p = pts.map(([x, y], i) => [
      x + (s.rand(id * 977 + i * 31 + pass * 7 + f * 131) - 0.5) * a * 2,
      y + (s.rand(id * 577 + i * 17 + pass * 11 + f * 71) - 0.5) * a * 2,
    ]);
    if (closed) {
      // overshoot past the start, like a hand closing a shape
      const [x0, y0] = p[0], [x1, y1] = p[1];
      p.push([x0 + (x1 - x0) * 0.35 + (s.rand(id + f) - 0.5) * a * 3, y0 + (y1 - y0) * 0.35 + (s.rand(id * 3 + f) - 0.5) * a * 3]);
    }
    ctx.save();
    ctx.globalAlpha = pass ? 0.4 : 0.92;
    ctx.strokeStyle = color;
    ctx.lineWidth = (pass ? w * 0.45 : w) / k;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    trace(ctx, p, false);
    ctx.stroke();
    ctx.restore();
  }
}

// 3. Color texture: flat fill with a few soft darker and lighter patches.
export function fill(ctx, s, pts, color, { id = 0, shade, patches = 4 } = {}) {
  ctx.save();
  trace(ctx, pts, true);
  ctx.fillStyle = color;
  ctx.fill();
  ctx.clip();
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  for (let i = 0; i < patches; i++) {
    ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.07)' : (shade ?? 'rgba(40,25,15,0.10)');
    ctx.globalAlpha = i % 2 ? 1 : 0.55;
    ctx.beginPath();
    ctx.ellipse(x0 + s.rand(id * 13 + i) * (x1 - x0), y0 + s.rand(id * 29 + i) * (y1 - y0), (x1 - x0) * (0.2 + s.rand(id + i * 5) * 0.3), (y1 - y0) * (0.15 + s.rand(id * 7 + i) * 0.25), s.rand(id + i) * 3, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

// 2. Hatch texture: loose diagonal strokes inside a shape, only over part of
// it (`from`/`to` are 0..1 of its width along the hatch direction).
export function hatch(ctx, s, pts, { id = 0, gap = 13, angle = -0.9, from = 0.55, to = 1, alpha = 0.45, w = 2, k = 1, color = PAL.ink } = {}) {
  const f = Math.floor(s.T * 6);
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const span = x1 - x0 + (y1 - y0);
  ctx.save();
  trace(ctx, pts, true);
  ctx.clip();
  ctx.strokeStyle = color;
  ctx.lineWidth = w / k;
  ctx.lineCap = 'round';
  ctx.globalAlpha = alpha;
  const g = gap / k;
  for (let t = x0 + (x1 - x0) * from - (y1 - y0); t < x0 + (x1 - x0) * to; t += g) {
    const r = s.rand(id * 101 + Math.round(t) + f * 7);
    const len = Math.min((y1 - y0) * (0.25 + r * 0.5), (40 + r * 45) / k);
    const yStart = y0 + s.rand(id * 53 + Math.round(t)) * (y1 - y0);
    ctx.beginPath();
    ctx.moveTo(t + (r - 0.5) * 3, yStart);
    ctx.lineTo(t + Math.cos(angle) * len + (r - 0.5) * 3, yStart - Math.sin(angle) * len * -1);
    ctx.stroke();
  }
  ctx.restore();
  void span;
}

// fill + hatch + rough outline in one go
export function part(ctx, s, pts, color, opt = {}) {
  fill(ctx, s, pts, color, opt);
  if (opt.hatch !== false) hatch(ctx, s, pts, { id: opt.id, k: opt.k, ...(opt.hatch || {}) });
  rough(ctx, s, pts, { id: opt.id, k: opt.k, w: opt.w ?? 4.2 });
}

// ---- a chunky caricature Arctic local -------------------------------------
// Feet centre at 0,0; about 1010 units tall. mood: 'stern' | 'alarmed'.

export function local(ctx, s, { x, y, scale = 0.8, mood = 'stern', bob = 0, flip = false }) {
  const k = scale;
  ctx.save();
  ctx.translate(x, y + Math.sin(s.T * 2.4) * bob);
  ctx.scale(flip ? -k : k, k);
  const P = (pts) => sub(pts, 3);
  const o = { k };

  // boots
  part(ctx, s, ellipsePts(-100, -35, 95, 42, 26, 0.05, 2), PAL.boots, { ...o, id: 11, hatch: { from: 0.4, gap: 10 } });
  part(ctx, s, ellipsePts(100, -35, 95, 42, 26, 0.05, 3), PAL.boots, { ...o, id: 12, hatch: { from: 0.5, gap: 10 } });
  // legs
  part(ctx, s, P([[-160, -260], [-45, -262], [-40, -60], [-150, -58]]), PAL.pants, { ...o, id: 13, hatch: { from: 0.6 } });
  part(ctx, s, P([[45, -262], [160, -258], [150, -60], [40, -62]]), PAL.pants, { ...o, id: 14, hatch: { from: 0.7 } });
  rough(ctx, s, sub([[-100, -230], [-96, -90]], 3, false), { ...o, id: 15, w: 2.2, closed: false });
  rough(ctx, s, sub([[100, -230], [96, -90]], 3, false), { ...o, id: 16, w: 2.2, closed: false });
  // arms (behind the coat edge)
  const armL = P([[-235, -630], [-180, -600], [-215, -330], [-300, -340]]);
  const armR = P([[235, -630], [180, -600], [215, -330], [300, -340]]);
  part(ctx, s, armL, PAL.coatShade, { ...o, id: 17, hatch: { from: 0.2, gap: 11 } });
  part(ctx, s, armR, PAL.coatShade, { ...o, id: 18, hatch: { from: 0.5, gap: 11 } });
  // the parka: broad, boxy, wider at the hem
  const coat = P([[-215, -660], [215, -660], [260, -250], [-260, -250]]);
  part(ctx, s, coat, PAL.coat, { ...o, id: 19, hatch: { from: 0.72, gap: 12 } });
  // quilting lines, slightly crooked
  for (let i = -2; i <= 2; i++) rough(ctx, s, sub([[i * 85, -640], [i * 100 + 4, -270]], 4, false), { ...o, id: 30 + i, w: 1.8, closed: false, amp: 2.6 });
  // chest pocket with a pencil
  rough(ctx, s, P([[-170, -560], [-90, -560], [-92, -480], [-168, -482]]), { ...o, id: 36, w: 2.4 });
  part(ctx, s, P([[-140, -600], [-128, -600], [-128, -555], [-140, -555]]), PAL.hat, { ...o, id: 37, hatch: false, w: 2 });
  // mittens, oversized
  part(ctx, s, ellipsePts(-290, -300, 72, 62, 24, 0.07, 5), PAL.mitt, { ...o, id: 20, hatch: { from: 0.45, gap: 10 } });
  part(ctx, s, ellipsePts(290, -300, 72, 62, 24, 0.07, 6), PAL.mitt, { ...o, id: 21, hatch: { from: 0.55, gap: 10 } });
  rough(ctx, s, sub([[-330, -330], [-345, -280]], 2, false), { ...o, id: 22, w: 2, closed: false });
  // scarf band and hanging tail with diagonal stripes
  part(ctx, s, P([[-160, -690], [160, -690], [170, -630], [-170, -630]]), PAL.scarf, { ...o, id: 23, hatch: { from: 0, gap: 22, alpha: 0.6, w: 5, color: PAL.scarfStripe } });
  part(ctx, s, P([[40, -640], [110, -645], [118, -440], [46, -430]]), PAL.scarf, { ...o, id: 24, hatch: { from: 0, gap: 24, alpha: 0.6, w: 6, color: PAL.scarfStripe } });
  // ears
  part(ctx, s, ellipsePts(-178, -800, 34, 48, 18, 0.06, 7), PAL.skin, { ...o, id: 25, hatch: false });
  part(ctx, s, ellipsePts(178, -800, 34, 48, 18, 0.06, 8), PAL.skin, { ...o, id: 26, hatch: false });
  // head: big rounded box, broad jaw
  const head = P([[-165, -920], [-60, -945], [60, -945], [165, -920], [180, -800], [165, -700], [100, -662], [-100, -662], [-165, -700], [-180, -800]]);
  part(ctx, s, head, PAL.skin, { ...o, id: 27, shade: 'rgba(150,70,50,0.12)', hatch: { from: 0.78, gap: 11, alpha: 0.35 } });
  // cheeks
  ctx.save(); ctx.globalAlpha = 0.35; ctx.fillStyle = PAL.cheek;
  ctx.beginPath(); ctx.ellipse(-110, -735, 38, 24, 0, 0, Math.PI * 2); ctx.ellipse(110, -735, 38, 24, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  // stubble
  ctx.save(); ctx.fillStyle = PAL.hair; ctx.globalAlpha = 0.5;
  for (let i = 0; i < 70; i++) { const a = Math.PI * (0.1 + 0.8 * s.rand(400 + i)); const r = 0.75 + 0.22 * s.rand(500 + i); ctx.fillRect(Math.cos(a) * 150 * r, -760 + Math.sin(a) * 95 * r, 3, 3); }
  ctx.restore();
  // knit hat with ribbing and a pompom
  const hat = P([[-178, -880], [-150, -990], [-60, -1035], [60, -1035], [150, -990], [178, -880]]);
  part(ctx, s, hat, PAL.hat, { ...o, id: 28, hatch: { from: 0.6, gap: 12 } });
  part(ctx, s, P([[-185, -905], [185, -905], [188, -860], [-188, -860]]), PAL.hatShade, { ...o, id: 29, hatch: false });
  for (let i = -4; i <= 4; i++) rough(ctx, s, sub([[i * 40, -900], [i * 41, -866]], 2, false), { ...o, id: 40 + i, w: 1.8, closed: false });
  part(ctx, s, ellipsePts(0, -1055, 40, 34, 18, 0.12, 9), PAL.paper, { ...o, id: 49, hatch: false });
  // eyebrows: thick graphic shapes; low and heavy when stern, high when alarmed
  const lift = mood === 'alarmed' ? -26 : 0;
  const tilt = mood === 'alarmed' ? 10 : -8;
  part(ctx, s, P([[-120, -842 + lift - tilt], [-25, -850 + lift + tilt], [-25, -828 + lift + tilt], [-118, -822 + lift - tilt]]), PAL.hair, { ...o, id: 50, hatch: false, w: 3 });
  part(ctx, s, P([[25, -850 + lift + tilt], [120, -842 + lift - tilt], [118, -822 + lift - tilt], [25, -828 + lift + tilt]]), PAL.hair, { ...o, id: 51, hatch: false, w: 3 });
  // eyes: small pupils, heavy lids
  const eyeR = mood === 'alarmed' ? 22 : 16;
  for (const ex of [-68, 68]) {
    fill(ctx, s, ellipsePts(ex, -797, 26, eyeR, 16, 0.02, 10), '#F4EFE4', { id: 52, patches: 0 });
    ctx.save(); ctx.fillStyle = PAL.ink; ctx.beginPath(); ctx.arc(ex + 3, -795, 7, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    rough(ctx, s, sub([[ex - 27, -800], [ex - 10, -812 - (eyeR - 16)], [ex + 12, -812 - (eyeR - 16)], [ex + 27, -800]], 2, false), { ...o, id: 53 + ex, w: 4.5, closed: false });
    // glasses
    rough(ctx, s, ellipsePts(ex, -797, 46, 40, 22, 0.03, 11), { ...o, id: 55 + ex, w: 3.2 });
  }
  rough(ctx, s, sub([[-22, -805], [0, -812], [22, -805]], 2, false), { ...o, id: 57, w: 3, closed: false });
  // big nose
  part(ctx, s, ellipsePts(0, -748, 42, 50, 20, 0.08, 12, 0.1), PAL.skin, { ...o, id: 58, shade: 'rgba(150,70,50,0.25)', hatch: { from: 0.55, gap: 8, alpha: 0.4 } });
  // mustache: a dense dark mass with a ragged lower edge
  const mus = [[-95, -712], [-50, -728], [0, -718], [50, -728], [95, -712], [85, -690], [60, -698], [40, -686], [15, -696], [0, -684], [-15, -696], [-40, -686], [-60, -698], [-85, -690]];
  part(ctx, s, mus, PAL.hair, { ...o, id: 59, hatch: false, w: 3 });
  // small mouth
  const m = mood === 'alarmed' ? [[-18, -676], [0, -664], [18, -676], [0, -684]] : [[-22, -674], [22, -676]];
  rough(ctx, s, m, { ...o, id: 60, w: 3.5, closed: mood === 'alarmed' });
  ctx.restore();
}

// ---- a chunky polar bear, walking, facing left. Feet centre at 0,0 --------

export function bear(ctx, s, { x, y, scale = 1, t = 0 }) {
  const k = scale;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(k, k);
  const o = { k };
  const step = Math.sin(t * 6);
  const legs = [[-120, 1, 61], [-50, -1, 62], [70, 1, 63], [135, -1, 64]];
  legs.forEach(([lx, ph, id]) => {
    const dx = step * ph * 14;
    part(ctx, s, sub([[lx - 34 + dx, -150], [lx + 34 + dx, -150], [lx + 36 + dx * 1.4, -6], [lx - 38 + dx * 1.4, -4]], 3), PAL.bear, { ...o, id, hatch: { from: 0.5, gap: 10 } });
  });
  const body = ellipsePts(10, -170, 190, 105, 34, 0.05, 13);
  part(ctx, s, body, PAL.bear, { ...o, id: 65, shade: 'rgba(120,100,60,0.12)', hatch: { from: 0.0, to: 0.45, gap: 12, alpha: 0.35 } });
  // head and snout
  const head = ellipsePts(-205, -205 + step * 3, 78, 62, 26, 0.06, 14, -0.25);
  part(ctx, s, head, PAL.bear, { ...o, id: 66, hatch: { from: 0.6, gap: 10, alpha: 0.35 } });
  part(ctx, s, ellipsePts(-275, -188 + step * 3, 40, 30, 18, 0.05, 15), PAL.bear, { ...o, id: 67, hatch: false });
  part(ctx, s, ellipsePts(-180, -262 + step * 3, 20, 18, 14, 0.08, 16), PAL.bear, { ...o, id: 68, hatch: false });
  ctx.save(); ctx.fillStyle = PAL.ink;
  ctx.beginPath(); ctx.ellipse(-307, -196 + step * 3, 12, 9, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.arc(-232, -222 + step * 3, 7, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  rough(ctx, s, sub([[-300, -168], [-270, -164], [-245, -172]], 2, false), { ...o, id: 69, w: 2.5, closed: false });
  ctx.restore();
}

// ---- scenery --------------------------------------------------------------

export function backdrop(s) {
  s.draw({ at: -1 }, (ctx) => {
    ctx.fillStyle = PAL.bg;
    ctx.fillRect(0, 0, s.W, s.H);
    // a little uneven paint in the flat background
    for (let i = 0; i < 6; i++) {
      ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.03)' : 'rgba(30,40,45,0.035)';
      ctx.beginPath();
      ctx.ellipse(s.rand(i) * s.W, s.rand(i + 50) * s.H, 260 + s.rand(i + 9) * 300, 180 + s.rand(i + 3) * 200, s.rand(i + 7) * 3, 0, Math.PI * 2);
      ctx.fill();
    }
  });
}

export function ground(ctx, s, yTop = 1300) {
  const pts = sub([[-30, yTop + 20], [300, yTop - 10], [700, yTop + 15], [1110, yTop - 5], [1110, s.H + 30], [-30, s.H + 30]], 5);
  part(ctx, s, pts, PAL.snow, { id: 80, shade: 'rgba(80,90,100,0.10)', hatch: { from: 0, to: 1, gap: 34, alpha: 0.22 } });
}

export function mountains(ctx, s, base = 1000) {
  part(ctx, s, sub([[-40, base], [230, base - 380], [500, base]], 4), PAL.mountain, { id: 81, hatch: { from: 0.55, gap: 14, alpha: 0.4 } });
  part(ctx, s, sub([[330, base], [640, base - 470], [960, base]], 4), PAL.mountainShade, { id: 82, hatch: { from: 0.6, gap: 14, alpha: 0.4 } });
  part(ctx, s, sub([[760, base], [960, base - 300], [1160, base]], 4), PAL.mountain, { id: 83, hatch: { from: 0.6, gap: 14, alpha: 0.4 } });
  part(ctx, s, sub([[640, base - 470], [575, base - 380], [612, base - 392], [640, base - 365], [672, base - 390], [705, base - 380]], 2), PAL.snow, { id: 84, hatch: false, w: 3 });
}

export function houses(ctx, s, x = 70, y = 1010) {
  ['#A4553E', '#B08A3E', '#5E7F9A'].forEach((col, i) => {
    const hx = x + i * 100, hy = y - i * 5;
    part(ctx, s, sub([[hx, hy - 80], [hx + 86, hy - 80], [hx + 86, hy], [hx, hy]], 2), col, { id: 90 + i, hatch: { from: 0.6, gap: 9 } });
    part(ctx, s, sub([[hx - 10, hy - 80], [hx + 43, hy - 125], [hx + 96, hy - 80]], 2), '#4A3428', { id: 95 + i, hatch: false });
  });
}
