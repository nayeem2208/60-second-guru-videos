import { PAL, backdrop, ground, mountains, houses, local, bear } from './sketch.js';

export default {
  hook(s) {
    s.camera([{ at: 0, zoom: 1.08, x: s.cx, y: s.cy }, { at: 0.05, zoom: 1.0, dur: 0.6 }]);
    backdrop(s);
    s.draw({ at: -1, box: { x: 540, y: 1150, w: 620, h: 820 } }, (ctx) => {
      ground(ctx, s, 1430);
      local(ctx, s, { x: 540, y: 1500, scale: 0.78, mood: 'stern', bob: 3 });
    });
    s.short.hook('No visa *needed here*', { kicker: '60 Second Guru', kickerColor: PAL.accent, keyBg: PAL.accent, y: s.safe.y + 90, at: 0 });
    s.short.sticker('*NO* VISA', { x: 820, y: 760, size: 64, rotate: 8, at: 'visa', overlap: true });
  },
  bears(s) {
    s.camera([]); s.short.jolt('polar');
    backdrop(s);
    s.draw({ at: -1, box: { x: 540, y: 1150, w: 1000, h: 700 } }, (ctx) => {
      mountains(ctx, s, 1010);
      ground(ctx, s, 1000);
      houses(ctx, s, 60, 1010);
      local(ctx, s, { x: 250, y: 1420, scale: 0.42, mood: s.t > s.time('polar') ? 'alarmed' : 'stern' });
    });
    s.draw({ at: 'polar', box: { x: 760, y: 1240, w: 480, h: 260 } }, (ctx, life) => {
      const x = 1320 - Math.min(1, life.local / 1.6) * 560;
      bear(ctx, s, { x, y: 1360, scale: 0.95, t: life.local });
    });
    s.short.sticker('Carry a bear *deterrent*', { x: s.cx, y: s.safe.y + 200, size: 56, rotate: -3, at: 'scare' });
  },
  ask(s) {
    backdrop(s);
    s.draw({ at: -1, box: { x: 540, y: 1250, w: 600, h: 700 } }, (ctx) => {
      ground(ctx, s, 1450);
      local(ctx, s, { x: 540, y: 1520, scale: 0.6, mood: 'stern', bob: 4 });
    });
    s.text('Would you move there?', { x: s.cx, y: s.safe.y + 60, size: 70, weight: 800, color: PAL.ink, at: 0 });
    const bw = 300;
    s.box('YES', { x: s.cx - bw / 2 - 20, y: s.safe.y + 230, w: bw, h: 150, size: 100, fill: '#7FA36B', textColor: PAL.ink, border: false, radius: 18, at: 'yes' });
    s.box('NO', { x: s.cx + bw / 2 + 20, y: s.safe.y + 230, w: bw, h: 150, size: 100, fill: PAL.accent, textColor: '#F4EFE4', border: false, radius: 18, at: 'no' });
  },
};
