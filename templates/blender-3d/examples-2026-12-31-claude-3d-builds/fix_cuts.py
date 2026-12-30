"""v2 cuts: the camera holds (CONSTANT) to the frame before each cut and jumps on the cut frame, so only the cut frame
can carry motion blur from both shots. Replace just that frame with the next one (no frozen frames)."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
F = lambda t: int(round(t * 24)) + 1
def W(sc, w, nth=0):
    s = SC[sc]; return s['start'] + [x for x in s['words'] if x['text'].lower().strip('.,?!\'') == w][nth]['start']
cuts = [SC[k]['start'] for k in ('what', 'test', 'build', 'catch', 'ending')] + [W('build', 'download')]
FR = os.path.join(HERE, 'out3d/frames')
for t in cuts:
    c = F(t)
    for a, b in ((c + 1, c),):
        pa = os.path.join(FR, f'{a:05d}.png')
        if os.path.exists(pa):
            shutil.copy(pa, os.path.join(FR, f'{b:05d}.png'))
    print('cut', c)
