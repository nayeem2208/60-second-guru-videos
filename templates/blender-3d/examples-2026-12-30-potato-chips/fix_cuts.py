"""Replace frames smeared by motion blur where the camera jumps (scene cuts and in-scene cuts)."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
F = lambda t: int(round(t * 24)) + 1
def W(sc, w, nth=0):
    s = SC[sc]; return s['start'] + [x for x in s['words'] if x['text'].lower().strip('.,?!\'') == w][nth]['start']
END = lambda sc: SC[sc]['start'] + SC[sc]['dur']
jumps = [(END('hook') - 0.05, SC['legend']['start']),
         (W('legend', 'a') - 0.1, W('legend', 'a') - 0.05), (W('legend', 'so') - 0.1, W('legend', 'so') - 0.05),
         (W('legend', 'fries', 1) - 0.3, W('legend', 'fries', 1) - 0.25), (W('legend', 'take') - 0.2, W('legend', 'take') - 0.1),
         (END('legend') - 0.05, SC['twist']['start']),
         (W('twist', 'that', 1) - 0.15, W('twist', 'that', 1) - 0.1), (W('twist', 'and') - 0.12, W('twist', 'and') - 0.05),
         (END('twist') - 0.05, SC['older']['start']), (END('older') - 0.05, SC['ending']['start'])]
FR = os.path.join(HERE, 'out3d/frames')
for a, b in jumps:
    fa, fb = F(a), F(b)
    before = os.path.join(FR, f'{max(1, fa - 1):05d}.png'); after = os.path.join(FR, f'{fb + 3:05d}.png')
    for f in range(fa, fb + 3):
        src = before if f < (fa + fb) / 2 else after
        shutil.copy(src, os.path.join(FR, f'{f:05d}.png'))
    print('fixed', fa, fb + 2)
# the twist and older shots key their first camera pose ~0.4 s into the scene, so the camera slides across the cut: hold the first clean frame
for a, b in ((F(SC['twist']['start']), F(SC['twist']['start'] + 0.5)), (F(SC['older']['start']), F(SC['older']['start'] + 0.45))):
    for f in range(a, b):
        shutil.copy(os.path.join(FR, f'{b:05d}.png'), os.path.join(FR, f'{f:05d}.png'))
