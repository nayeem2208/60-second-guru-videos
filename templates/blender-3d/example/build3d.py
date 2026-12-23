"""Blender build for 'The slow car always catches you' (3D test, 23 Dec 2026).
Usage:  ~/bvenv/bin/python build3d.py --stills 0,0.3,1,3   (test frames to out3d/stills)
        ~/bvenv/bin/python build3d.py --render [--from N --to M]  (frames to out3d/frames)
"""
import sys, json, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from lib3d import *  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']


def T(scene, mark=None, word=None, nth=0):
    s = SC[scene]
    if mark:
        return s['start'] + s['marks'][mark]
    if word:
        hits = [w for w in s['words'] if w['text'].lower().strip('.,?!%') == word.lower().strip('%')]
        return s['start'] + hits[nth]['start']
    return s['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


args = sys.argv
RES = tuple(int(x) for x in os.environ.get('RES', '540x960').split('x'))
sc_ = reset(DUR, res=RES, samples=int(os.environ.get('SAMPLES', 10)))
if os.environ.get('ENGINE') == 'EEVEE':
    sc_.render.engine = 'BLENDER_EEVEE'
    sc_.eevee.taa_render_samples = 16
else:
    sc_.cycles.use_adaptive_sampling = True
    sc_.cycles.adaptive_threshold = 0.05
    sc_.cycles.max_bounces = 3
    sc_.cycles.diffuse_bounces = 1
    sc_.cycles.glossy_bounces = 1
    sc_.render.use_persistent_data = True
studio(length=800, flash_keys=[(T('flash'), END('flash')), (T('eight'), END('eight'))])
cam = camera(lens=35)
for L in lights():
    L.parent = cam
    # lights were placed in world space around the origin; keep them relative to the camera
    L.location = (L.location.x, L.location.z - 5, L.location.y + 12)

ZONE = {k: i * 40 for i, k in enumerate(['hook', 'flash', 'law', 'example', 'eight', 'twist', 'ending'])}


def cam_for(scene, off=(0, 0, 0), target_off=(0, 0, 0), t=None):
    zx = ZONE[scene]
    cam_key(cam, T(scene) if t is None else t, (zx - 5 + off[0], -14 + off[1], 6.2 + off[2]),
            (zx + 1 + target_off[0], 0 + target_off[1], 1.0 + target_off[2]))


# ------------------------------------------------ host, parented to the camera
h = host(parent=cam, loc=(0.0, -3.05, -7.2), scale=0.78)
h['root'].rotation_euler = (math.radians(-90), 0, 0)
words = [dict(start=s['start'] + w['start'], end=s['start'] + w['end']) for s in TL['scenes'] for w in s['words']]
host_lipsync(h, words)
host_blinks(h, DUR)
host_idle(h, DUR)
host_set_pose(h, 0, 'shock')
host_pose(h, T('flash') + 0.05, 'point')
host_pose(h, T('law') + 0.1, 'talk')
host_pose(h, T('law', word='catches'), 'shock')
host_pose(h, T('example') + 0.1, 'talk')
host_pose(h, T('example', word='catches'), 'shrug')
host_pose(h, T('eight') + 0.05, 'shock')
host_pose(h, T('twist') + 0.1, 'talk')
host_pose(h, T('twist', mark='m') + 0.5, 'shrug')
host_pose(h, T('ending') + 0.1, 'talk')
host_pose(h, T('ending', mark='o'), 'point')

red = mat('red3d', BRAND['red'], rough=0.35, coat=0.5)
white3d = mat('white3d', '#FFFFFF', rough=0.35, coat=0.4)
sky3d = mat('sky3d', BRAND['sky'], rough=0.35, coat=0.5)
navy3d = mat('navy3d', BRAND['navy'], rough=0.4)

# ------------------------------------------------ 1. hook: the slow car rolls up at the red light
z = ZONE['hook']
road('r0', z - 14, z + 14)
rbox('stop0', (0.3, 6, 0.04), mat('paint', '#FFFFFF'), (z + 3.2, 0, 0.14), bevel=0.01)
you = car('you0', BRAND['sky'], 'YOU', (z + 0.9, 1.5, 0.12))
slow = car('slow0', '#8F9BA8', 'SLOW', (z - 7, -1.5, 0.12))
key_loc(slow, 0, (z - 4.2, -1.5, 0.12))
key_loc(slow, 0.55, (z + 0.6, -1.5, 0.12))
key_rot(slow, 0.5, (0, 0, 0)); key_rot(slow, 0.62, (0, math.radians(2.5), 0)); key_rot(slow, 0.8, (0, 0, 0))
tl0 = traffic_light('tl0', (z + 3.3, 3.5, 0), scale=0.9, state=[(0, 'red')])
n98 = text3d('n98', '98%', red, (z + 0.6, 0.5, 3.15), size=1.9, extrude=0.35, bevel=0.06)
visible(n98, T('hook', mark='b'), END('hook'))
pop(n98, T('hook', mark='b'), 1.0, dur=0.35)
cam_for('hook', off=(-0.5, 1.5, 0), target_off=(0, 0, 0))
cam_key(cam, END('hook') - 0.05, (z - 5.2, -11.8, 6.0), (z + 1, 0, 1.0))
jolt(cam, 0.18, amp=0.22)
jolt(cam, T('hook', mark='b'), amp=0.18)

# ------------------------------------------------ 2. flash: Dublin
z = ZONE['flash']
dub = text3d('dublin', 'DUBLIN', white3d, (z + 1, 0, 3.6), size=1.9, extrude=0.3, bevel=0.05)
visible(dub, T('flash', word='dublin'), END('flash'))
pop(dub, T('flash', word='dublin'), 1.0)
pin = empty('pin', (z + 1, -0.5, 5.6))
sphere('pin_head', 0.6, red, (0, 0, 0.6), parent=pin)
cyl('pin_tip', 0.12, 0.9, red, (0, 0, -0.2), parent=pin, bevel=0.02)
visible(pin, T('flash', word='math'), END('flash'))
key_loc(pin, T('flash', word='math'), (z + 1, -0.5, 8))
key_loc(pin, T('flash', word='math') + 0.25, (z + 1, -0.5, 5.4))
key_loc(pin, T('flash', word='math') + 0.4, (z + 1, -0.5, 5.7))
cam_for('flash')
cam_key(cam, END('flash') - 0.05, (z - 4.6, -13, 6.2), (z + 1, 0, 1.0))

# ------------------------------------------------ 3. law: the runner and the walker
z = ZONE['law']
rbox('track', (16, 3.2, 0.1), mat('track', '#D7E6F3', rough=0.8), (z + 0.5, 0, 0.05), bevel=0.04)
traffic_light('tl2', (z + 3.6, 1.6, 0), scale=0.8, state=[(0, 'green'), (T('law', mark='e') + 1.0, 'red')])
runner, rlegs = bean('runner', BRAND['sky'], (z - 1.6, -0.6, 0.1), 0.9)
walker, wlegs = bean('walker', BRAND['red'], (z - 2.3, 0.7, 0.1), 0.9)
te = T('law', mark='e')
for o in (runner, walker):
    visible(o, T('law', mark='d'))
key_loc(runner, te, (z - 1.6, -0.6, 0.1)); key_loc(runner, te + 1.1, (z + 3.0, -0.6, 0.1))
key_loc(walker, te, (z - 2.3, 0.7, 0.1)); key_loc(walker, END('law'), (z + 2.4, 0.7, 0.1))
walk_cycle(rlegs, te, te + 1.1, rate=5, amp=0.9)
walk_cycle(wlegs, te, END('law'), rate=1.6, amp=0.5)
cam_for('law', off=(0.5, 2, -0.5), target_off=(0, 0, -0.4))
cam_key(cam, END('law') - 0.05, (z - 3.8, -11.2, 5.6), (z + 1.4, 0, 0.8))
jolt(cam, T('law', word='catches'), amp=0.15)

# ------------------------------------------------ 4. example: 5 s ahead, lights every 30 s, 42 %
z = ZONE['example']
road('r3', z - 14, z + 14)
rbox('stop3', (0.3, 6, 0.04), mat('paint', '#FFFFFF'), (z + 3.2, 0, 0.14), bevel=0.01)
tc = T('example', word='catches')
you3 = car('you3', BRAND['sky'], 'YOU', (z + 2.0, 1.5, 0.12))
key_loc(you3, T('example', mark='f'), (z - 1.0, 1.5, 0.12)); key_loc(you3, T('example', mark='f') + 1.0, (z + 2.0, 1.5, 0.12))
slow3 = car('slow3', '#8F9BA8', 'SLOW', (z - 2.6, -1.5, 0.12))
key_loc(slow3, T('example', mark='f'), (z - 5.5, -1.5, 0.12)); key_loc(slow3, T('example', mark='f') + 1.0, (z - 2.6, -1.5, 0.12))
key_loc(slow3, tc, (z - 2.6, -1.5, 0.12)); key_loc(slow3, tc + 0.7, (z + 1.8, -1.5, 0.12))
gap = empty('gap', (z - 0.2, -0.2, 3.2))
rbox('gap_plate', (2.4, 0.2, 0.9), white3d, (0, 0, 0), bevel=0.3, parent=gap)
text3d('gap_txt', '5 SEC', red, (0, -0.15, 0), size=0.55, extrude=0.05, bevel=0.01, parent=gap)
visible(gap, T('example', word='five'), T('example', word='42') - 0.05)
pop(gap, T('example', word='five'), 1.0)
tg = T('example', mark='g')
states = [(0, 'red')]
t = tg
k = 0
while t < T('example', mark='h'):
    states.append((t, 'green' if k % 2 == 0 else 'red')); t += 0.55; k += 1
states.append((T('example', mark='h'), 'red'))
traffic_light('tl3', (z + 3.3, 3.5, 0), scale=0.9, state=states)
clock = empty('clock', (z + 1.4, 3.5, 3.3))
rbox('clock_plate', (1.7, 0.2, 0.8), white3d, (0, 0, 0), bevel=0.25, parent=clock)
text3d('clock_txt', '30 S', navy3d, (0, -0.15, 0), size=0.5, extrude=0.05, bevel=0.01, parent=clock)
visible(clock, tg, T('example', word='42') - 0.05)
pop(clock, tg, 1.0)
n42 = text3d('n42', '42%', red, (z + 0.4, -0.4, 3.15), size=1.9, extrude=0.35, bevel=0.06)
t42 = T('example', word='42')
visible(n42, t42, END('example'))
pop(n42, t42, 1.0, dur=0.35)
cam_for('example', off=(0, 1, 0))
cam_key(cam, T('example', word='first'), (z - 4.6, -12.4, 6.1), (z + 1, 0, 1.0))
cam_key(cam, END('example') - 0.05, (z - 4.2, -11.4, 6.0), (z + 1, 0, 1.0))
jolt(cam, t42, amp=0.18)

# ------------------------------------------------ 5. eight lights, 98 %
z = ZONE['eight']
ti = T('eight', mark='i')
for i in range(8):
    o = traffic_light(f'tl8_{i}', (z - 2.9 + i * 0.95, 3.5, 0.0), scale=0.75, state=[(0, 'red')])
    visible(o, ti + i * 0.13)
    pop(o, ti + i * 0.13, 0.75, dur=0.25)
n98b = text3d('n98b', '98%', white3d, (z + 1, -2.5, 1.0), size=2.1, extrude=0.4, bevel=0.07)
visible(n98b, T('eight', mark='j'), END('eight'))
pop(n98b, T('eight', mark='j'), 1.0, dur=0.35)
cam_for('eight')
cam_key(cam, END('eight') - 0.05, (z - 4.5, -12.5, 6.2), (z + 1, 0, 1.0))
jolt(cam, T('eight', mark='j'), amp=0.2)

# ------------------------------------------------ 6. twist: your lead, light by light (bars)
z = ZONE['twist']
lead = [5, 0.25, 0.25, 0.25, 11, 0.25, 0.25, 0.25, 15, 0.25]
tk = T('twist', mark='k')
base = rbox('chart_base', (6.9, 1.8, 0.25), white3d, (z + 1.0, 0.5, 0.6), bevel=0.1)
for i, v in enumerate(lead):
    hgt = 0.2 * v + 0.05
    b = rbox(f'bar{i}', (0.46, 0.7, 1.0), sky3d if v > 1 else red, (z - 1.8 + i * 0.62, 0.5, 0.75), bevel=0.1)
    t0 = tk + 0.15 + i * 0.22
    key_scale(b, 0, (1, 1, 0.001)); key_scale(b, t0, (1, 1, 0.001)); key_scale(b, t0 + 0.25, (1, 1, hgt))
    b.location.z = 0.73
    # grow upward: origin at bottom by shifting mesh
    for v_ in b.data.vertices:
        v_.co.z += 0.5
avg = empty('avg', (z + 1.0, 0.0, 0.75 + 0.2 * 5))
for i in range(9):
    rbox(f'avg{i}', (0.45, 0.1, 0.1), red, (-3.0 + i * 0.75, 0, 0), bevel=0.05, parent=avg)
visible(avg, T('twist', word='average'), END('twist'))
pop(avg, T('twist', word='average'), 1.0)
for i, v in enumerate(lead):
    if v < 1 and lead[i - 1] > 1:
        s = sphere(f'redlight{i}', 0.2, mat('redglow', BRAND['red'], emit=4.0), (z - 1.8 + i * 0.62, -0.3, 1.25))
        visible(s, T('twist', mark='m') + 0.1 * i / 4, END('twist'))
        pop(s, T('twist', mark='m') + 0.1 * i / 4, 1.0)
cam_for('twist', off=(0.8, 1.6, 0.2), target_off=(0, 0, -0.5))
cam_key(cam, END('twist') - 0.05, (z - 4.0, -11.6, 6.3), (z + 1, 0, 0.6))

# ------------------------------------------------ 7. ending: YES / NO buttons
z = ZONE['ending']
for i, (txt, m, x) in enumerate((('YES', sky3d, -0.75), ('NO', red, 2.75))):
    btn = empty(f'btn{i}', (z + x, 0, 3.4))
    rbox(f'btn{i}_cap', (3.1, 1.1, 1.8), m, (0, 0, 0), bevel=0.5, parent=btn)
    text3d(f'btn{i}_txt', txt, white3d, (0, -0.57, -0.05), size=1.0, extrude=0.08, bevel=0.02, parent=btn)
    visible(btn, T('ending') + 0.05 + i * 0.15)
    pop(btn, T('ending') + 0.05 + i * 0.15, 1.0)
    tp = T('ending', word='yes' if i == 0 else 'no')
    key_scale(btn, tp, 1.0); key_scale(btn, tp + 0.08, (1.05, 1.05, 0.88)); key_scale(btn, tp + 0.2, 1.0)
fol = empty('follow', (z + 1.0, -0.5, 1.3))
rbox('follow_pill', (5.0, 0.4, 0.95), navy3d, (0, 0, 0), bevel=0.45, parent=fol)
text3d('follow_txt', '+ FOLLOW', white3d, (0, -0.25, -0.02), size=0.6, extrude=0.04, bevel=0.01, parent=fol)
visible(fol, T('ending', mark='o'))
pop(fol, T('ending', mark='o'), 1.0)
cam_for('ending')
cam_key(cam, END('ending'), (z - 4.4, -12.6, 6.2), (z + 1, 0, 1.0))

# hard cuts: duplicate the camera key of each scene start one frame earlier with the previous pose
# (bezier between the last key of a scene and the first of the next is one frame long, so it reads as a cut)

if '--stills' in args:
    ts = [float(x) for x in args[args.index('--stills') + 1].split(',')]
    os.makedirs(os.path.join(HERE, 'out3d/stills'), exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(F(t))
        bpy.context.scene.render.filepath = os.path.join(HERE, f'out3d/stills/t{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'out3d/slowcar.blend'))
if '--render' in args:
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe = int(args[args.index('--to') + 1]) if '--to' in args else None
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe)
