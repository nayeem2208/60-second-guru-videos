import { PAL, sky, birds, house, pole, ink, person, snow, peaks, plane, brushText } from './poster.js';

function town(ctx, s, base) {
  house(ctx, s, { x: 30, base, w: 150, h: 210, wall: PAL.orange, side: PAL.orangeDark, roof: PAL.red, id: 10 });
  house(ctx, s, { x: 245, base: base - 6, w: 130, h: 170, wall: PAL.yellow, side: PAL.yellowDark, roof: PAL.red, id: 30 });
  house(ctx, s, { x: 430, base: base + 4, w: 170, h: 250, wall: PAL.paleBlue, side: PAL.blue, roof: PAL.navy, roofType: 'flat', id: 50 });
  house(ctx, s, { x: 660, base: base - 4, w: 135, h: 185, wall: PAL.red, side: PAL.orangeDark, roof: PAL.navy, id: 70 });
  house(ctx, s, { x: 850, base, w: 150, h: 215, wall: PAL.green, side: PAL.greenDark, roof: PAL.red, id: 90 });
  pole(ctx, s, 215, base + 20, 330, 120);
  pole(ctx, s, 630, base + 20, 360, 122);
  pole(ctx, s, 1030, base + 20, 320, 124);
  ink(ctx, s, [[-20, base - 280], [215, base - 300], [630, base - 330], [1030, base - 290], [1110, base - 280]], { id: 126, w: 1.8, sag: 26 });
  ink(ctx, s, [[-20, base - 250], [215, base - 285], [630, base - 315], [1030, base - 275], [1110, base - 250]], { id: 127, w: 1.6, sag: 34 });
}

export default {
  hook(s) {
    s.camera([{ at: 0, zoom: 1.07, x: s.cx, y: s.cy }, { at: 0.05, zoom: 1.0, dur: 3 }]);
    sky(s);
    s.draw({ at: -1, box: { x: 540, y: 1250, w: 1000, h: 700 } }, (ctx) => {
      birds(ctx, s, [[180, 700, 18], [240, 670, 13], [880, 620, 16]]);
      peaks(ctx, s, 1020);
      town(ctx, s, 1200);
      snow(ctx, s, 1195);
      person(ctx, s, 300 + s.t * 40, 1330, { scale: 1.1, color: PAL.blue, t: s.t, id: 140 });
      brushText(ctx, s, 'NO VISA', s.cx, 455, 150);
      brushText(ctx, s, 'NEEDED HERE', s.cx, 585, 110);
    });
    s.short.kicker('60 Second Guru', { x: s.cx, y: 316, color: PAL.navy, at: 0 });
    s.text('NO VISA', { x: s.cx, y: 455, size: 150, weight: 900, color: PAL.white, at: 0 });
    s.text('NEEDED HERE', { x: s.cx, y: 585, size: 110, weight: 900, color: PAL.yellow, at: 0 });
    s.short.sticker('Svalbard, *Norway*', { x: s.cx + 160, y: 715, size: 52, rotate: -4, at: 'visa' });
  },
  bears(s) {
    s.camera([]);
    s.short.jolt('polar');
    sky(s);
    s.draw({ at: -1, box: { x: 540, y: 1250, w: 1000, h: 700 } }, (ctx) => {
      birds(ctx, s, [[700, 560, 16], [760, 590, 12]]);
      peaks(ctx, s, 1060);
      house(ctx, s, { x: 20, base: 1180, w: 140, h: 200, wall: PAL.orange, side: PAL.orangeDark, roof: PAL.red, id: 10 });
      house(ctx, s, { x: 210, base: 1176, w: 120, h: 160, wall: PAL.yellow, side: PAL.yellowDark, roof: PAL.navy, id: 30 });
      pole(ctx, s, 420, 1200, 300, 120);
      ink(ctx, s, [[-20, 920], [420, 905], [700, 960]], { id: 126, w: 1.8, sag: 30 });
      snow(ctx, s, 1175);
      person(ctx, s, 470, 1330, { scale: 1.2, color: PAL.red, id: 140 });
    });
    s.draw({ at: 'polar', box: { x: 780, y: 1250, w: 420, h: 240 } }, (ctx, life) => {
      const x = 1300 - Math.min(1, life.local / 1.6) * 500;
      const st = Math.sin(life.local * 6) * 10;
      [[-110, 1], [-45, -1], [60, 1], [120, -1]].forEach(([lx, ph], i) => plane(ctx, s, [[x + lx - 26 + st * ph, 1250], [x + lx + 26 + st * ph, 1250], [x + lx + 26 + st * ph * 1.4, 1350], [x + lx - 26 + st * ph * 1.4, 1350]], i % 2 ? PAL.snowShade : PAL.white, { id: 610 + i, outline: true }));
      plane(ctx, s, [[x - 170, 1170], [x - 40, 1120], [x + 120, 1125], [x + 190, 1180], [x + 170, 1260], [x - 150, 1265]], PAL.white, { id: 620, outline: true });
      plane(ctx, s, [[x - 140, 1230], [x + 160, 1228], [x + 168, 1262], [x - 150, 1265]], PAL.snowShade, { id: 621 });
      plane(ctx, s, [[x - 280, 1150], [x - 200, 1125], [x - 150, 1150], [x - 160, 1200], [x - 270, 1195]], PAL.white, { id: 622, outline: true });
      ctx.fillStyle = PAL.ink;
      ctx.beginPath(); ctx.arc(x - 275, 1170, 9, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x - 220, 1150, 6, 0, Math.PI * 2); ctx.fill();
    });
    s.short.sticker('Carry a bear *deterrent*', { x: s.cx, y: s.safe.y + 200, size: 56, rotate: -3, at: 'scare' });
  },
  ask(s) {
    sky(s);
    s.draw({ at: -1, box: { x: 540, y: 1300, w: 1000, h: 600 } }, (ctx) => {
      birds(ctx, s, [[200, 760, 16], [860, 720, 14]]);
      peaks(ctx, s, 1150);
      town(ctx, s, 1290);
      snow(ctx, s, 1285);
      brushText(ctx, s, 'WOULD YOU', s.cx, 400, 110);
      brushText(ctx, s, 'MOVE THERE?', s.cx, 510, 110);
    });
    s.text('WOULD YOU', { x: s.cx, y: 400, size: 110, weight: 900, color: PAL.white, at: 0 });
    s.text('MOVE THERE?', { x: s.cx, y: 510, size: 110, weight: 900, color: PAL.yellow, at: 0 });
    s.box('YES', { x: s.cx - 175, y: 690, w: 300, h: 150, size: 100, fill: PAL.green, textColor: PAL.white, border: false, radius: 6, at: 'yes' });
    s.box('NO', { x: s.cx + 175, y: 690, w: 300, h: 150, size: 100, fill: PAL.red, textColor: PAL.white, border: false, radius: 6, at: 'no' });
  },
};
