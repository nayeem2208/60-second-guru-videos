"""Replace frames smeared by motion blur where the camera jumps (scene cuts and the in-scene cut to the printer)."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
F = lambda t: int(round(t * 24)) + 1
def W(sc, w, nth=0):
    s = SC[sc]; return s['start'] + [x for x in s['words'] if x['text'].lower().strip('.,?!\'') == w][nth]['start']
END = lambda sc: SC[sc]['start'] + SC[sc]['dur']
jumps = [(END('hook') - 0.05, SC['what']['start']), (END('what') - 0.05, SC['test']['start']), (END('test') - 0.05, SC['build']['start']),
         (W('build', 'download') - 0.12, W('build', 'download')), (END('build') - 0.05, SC['catch']['start']), (END('catch') - 0.05, SC['ending']['start'])]
FR = os.path.join(HERE, 'out3d/frames')
for a, b in jumps:
    fa, fb = F(a), F(b)
    before = os.path.join(FR, f'{max(1, fa - 1):05d}.png'); after = os.path.join(FR, f'{fb + 3:05d}.png')
    for f in range(fa, fb + 3):
        shutil.copy(before if f < (fa + fb) / 2 else after, os.path.join(FR, f'{f:05d}.png'))
    print('fixed', fa, fb + 2)
