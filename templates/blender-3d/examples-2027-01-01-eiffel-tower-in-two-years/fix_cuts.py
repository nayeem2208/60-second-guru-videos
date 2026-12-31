"""v2 cuts: the camera holds (CONSTANT) to the frame before each cut and jumps on the cut frame, so only the cut frame
can carry motion blur from both shots. Replace just that frame with the next one (no frozen frames).
Cut times come from build3d.py --cuts (build/cuts.json)."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
cuts = json.load(open(os.path.join(HERE, 'build/cuts.json')))
F = lambda t: int(round(t * 24)) + 1
FR = os.path.join(HERE, 'out3d/frames')
for t in cuts:
    c = F(t)
    a = os.path.join(FR, f'{c + 1:05d}.png')
    if os.path.exists(a):
        shutil.copy(a, os.path.join(FR, f'{c:05d}.png'))
    print('cut', c)
