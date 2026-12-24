"""Blender build: Claude live translation (24 Dec 2026). No host on screen."""
import sys, json, math, os
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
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
        hits = [w for w in s['words'] if w['text'].lower().strip('.,?!%:') == word.lower()]
        return s['start'] + hits[nth]['start']
    return s['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


args = sys.argv
RES = tuple(int(x) for x in os.environ.get('RES', '540x960').split('x'))
sc_ = reset(DUR, res=RES, samples=int(os.environ.get('SAMPLES', 10)))
sc_.cycles.use_adaptive_sampling = True
sc_.cycles.adaptive_threshold = 0.05
sc_.cycles.max_bounces = 3
sc_.cycles.diffuse_bounces = 1
sc_.cycles.glossy_bounces = 1
sc_.render.use_persistent_data = True
studio(length=800, flash_keys=[(T('flash'), END('flash')), (T('ending'), END('ending'))])
cam = camera(lens=35)
for L in lights():
    L.parent = cam
    L.location = (L.location.x, L.location.z - 5, L.location.y + 12)

def jolt(obj, t, amp=0.15):
    bpy.context.scene.frame_set(F(t))
    base = obj.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))


ORDER = ['hook', 'flash', 'how', 'turns', 'catch', 'ending']
ZONE = {k: i * 40 for i, k in enumerate(ORDER)}

red = mat('red3d', BRAND['red'], rough=0.35, coat=0.5)
white3d = mat('white3d', '#FFFFFF', rough=0.35, coat=0.4)
sky3d = mat('sky3d', BRAND['sky'], rough=0.35, coat=0.5)
navy3d = mat('navy3d', BRAND['navy'], rough=0.4, coat=0.5)
yellow3d = mat('yellow3d', BRAND['yellow'], rough=0.35, coat=0.5)
screen = mat('screen', '#CFE7F8', rough=0.3, emit=0.4)
table_m = mat('table', '#D7E6F3', rough=0.7)


def C(scene, t, d=8.2, tz=2.3, cz=4.0, dx=0.0):
    z = ZONE[scene]
    cam_key(cam, t, (z + 0.2 + dx, -d, cz), (z + 0.2 + dx * 0.5, 0, tz))


def bubble(name, txt, loc, w=2.5, h=1.0, m=None, tm=None, tail=-1, size=0.5):
    e = empty(name, loc)
    rbox(name + '_p', (w, 0.3, h), m or white3d, (0, 0, 0), bevel=min(0.45, h * 0.45), parent=e)
    rbox(name + '_t', (0.4, 0.28, 0.4), m or white3d, (tail * w * 0.28, 0, -h * 0.5), bevel=0.08,
         rot=(0, math.radians(45), 0), parent=e)
    text3d(name + '_x', txt, tm or navy3d, (0, -0.2, -0.02), size=size, extrude=0.05, bevel=0.01, parent=e)
    return e


def phone(name, loc, s=1.0):
    e = empty(name, loc)
    e.scale = (s, s, s)
    rbox(name + '_b', (1.35, 0.2, 2.7), navy3d, (0, 0, 0), bevel=0.22, parent=e)
    rbox(name + '_s', (1.17, 0.06, 2.4), screen, (0, -0.1, 0.02), bevel=0.14, parent=e)
    rbox(name + '_m1', (0.7, 0.05, 0.32), navy3d, (-0.16, -0.15, 0.55), bevel=0.12, parent=e)
    rbox(name + '_m2', (0.7, 0.05, 0.32), sky3d, (0.16, -0.15, 0.05), bevel=0.12, parent=e)
    rbox(name + '_m3', (0.55, 0.05, 0.32), navy3d, (-0.22, -0.15, -0.45), bevel=0.12, parent=e)
    return e


def rings(name, loc, t0, t1, n=3):
    """sound-wave rings that grow from loc between t0 and t1"""
    for i in range(n):
        r = bpy.data.objects.get(name)  # noqa
        tor = empty(f'{name}{i}', loc)
        cyl(f'{name}{i}_c', 0.5, 0.06, sky3d, (0, 0, 0), rot=(math.radians(90), 0, 0), parent=tor, bevel=0.02)
        ts = t0 + i * 0.25
        visible(tor, ts, t1)
        key_scale(tor, ts, 0.3); key_scale(tor, ts + 0.6, 2.2)


def person(name, color, loc, face_right=True, s=0.95):
    root, legs = bean(name, color, loc, s)
    root.rotation_euler = (0, 0, 0 if face_right else math.pi)
    return root, legs


def bob(obj, t0, t1, amp=0.12, rate=2.2):
    base = obj.location.copy()
    t = t0; k = 0
    while t < t1:
        obj.location = (base.x, base.y, base.z + (amp if k % 2 else 0))
        obj.keyframe_insert('location', frame=F(t)); t += 1 / rate; k += 1
    obj.location = base


# ---------------------------------------------- 1. hook: two strangers, no shared language, then one phone
z = ZONE['hook']
you, _ = person('you', BRAND['sky'], (z - 1.3, 0, 0), True)
her, _ = person('her', BRAND['red'], (z + 1.7, 0.3, 0), False)
bob(you, 0, END('hook'), 0.1, 2.6); bob(her, 0.2, END('hook'), 0.1, 2.3)
b1 = bubble('b_hello', 'HELLO?', (z - 0.7, -0.6, 3.75), w=1.8, h=0.8, tail=-1, size=0.4)
b2 = bubble('b_hola', 'HOLA?', (z + 1.15, -0.6, 3.75), w=1.6, h=0.8, tail=1, size=0.4)
key_scale(b1, 0, 1.0); key_scale(b1, 0.1, 1.08); key_scale(b1, 0.2, 1.0)
visible(b1, -1, T('hook', mark='b')); visible(b2, 0.18, T('hook', mark='b'))
pop(b2, 0.18, 1.0, dur=0.25)
q = text3d('qmark', '?', red, (z + 0.2, -1.2, 1.9), size=2.8, extrude=0.4, bevel=0.06)
visible(q, 0.25, T('hook', mark='b')); pop(q, 0.25, 1.0, dur=0.3)
key_rot(q, 0.25, (math.radians(90), 0, math.radians(-15))); key_rot(q, 1.4, (math.radians(90), 0, math.radians(15)))
key_rot(q, 2.5, (math.radians(90), 0, math.radians(-10)))
ph = phone('ph0', (z + 0.1, -1.2, 1.9), 0.95)
tb = T('hook', mark='b')
visible(ph, tb)
key_loc(ph, tb, (z + 0.1, -1.2, 7.5)); key_loc(ph, tb + 0.3, (z + 0.1, -1.2, 1.8)); key_loc(ph, tb + 0.42, (z + 0.1, -1.2, 2.0))
rings('r0', (z + 0.1, -1.0, 2.0), tb + 0.5, END('hook'))
C('hook', 0, d=8.4); C('hook', END('hook') - 0.05, d=7.4)
jolt(cam, 0.25, amp=0.22); jolt(cam, tb + 0.3, amp=0.18)

# ---------------------------------------------- 2. flash: live translation, 50 languages
z = ZONE['flash']
globe = empty('globe', (z + 0.3, 0.5, 1.6))
sphere('globe_s', 1.5, white3d, (0, 0, 0), parent=globe)
for i, (a, b) in enumerate(((0, 0), (90, 0), (0, 90))):
    cyl(f'globe_r{i}', 1.55, 0.08, sky3d, (0, 0, 0), rot=(math.radians(a), math.radians(b), 0), parent=globe, bevel=0.02)
key_rot(globe, T('flash'), (0, 0, 0)); key_rot(globe, END('flash'), (0, 0, math.radians(120)))
pop(globe, T('flash'), 1.0, dur=0.3)
n50 = text3d('n50', '50', white3d, (z + 0.3, -1.6, 3.0), size=2.2, extrude=0.4, bevel=0.07)
t50 = T('flash', word='fifty')
visible(n50, t50, END('flash')); pop(n50, t50, 1.0, dur=0.35)
for i, (lang, x, zz) in enumerate((('FR', -1.1, 0.4), ('ES', 1.5, 0.6), ('JA', -1.0, 3.5), ('DE', 1.5, 3.4))):
    e = bubble(f'lang{i}', lang, (z + x, -1.0, zz), w=1.2, h=0.8, m=white3d, tm=sky3d, size=0.45, tail=1 if x < 0 else -1)
    ti = T('flash', mark='c') + 0.35 + i * 0.3
    visible(e, ti, END('flash')); pop(e, ti, 1.0, dur=0.25)
C('flash', T('flash'), d=8.6, tz=2.2); C('flash', END('flash') - 0.05, d=7.6, tz=2.2)
jolt(cam, t50, amp=0.2)

# ---------------------------------------------- 3. how: start a chat, then put the phone between you
z = ZONE['how']
ph3 = phone('ph3', (z + 0.3, -1.0, 2.0), 1.35)
key_rot(ph3, T('how'), (0, 0, math.radians(-12))); key_rot(ph3, T('how', mark='f') - 0.2, (0, 0, math.radians(8)))
pop(ph3, T('how'), 1.35, dur=0.3)
msg = empty('msg', (z + 0.3, -1.25, 2.4))
rbox('msg_p', (1.25, 0.06, 0.75), sky3d, (0, 0, 0), bevel=0.2, parent=msg)
text3d('msg_x', 'FRENCH?', white3d, (0, -0.06, 0), size=0.3, extrude=0.02, bevel=0.005, parent=msg)
visible(msg, T('how', word='help')); pop(msg, T('how', word='help'), 1.0, dur=0.25)
card = empty('card', (z + 0.3, -1.25, 1.35))
rbox('card_p', (1.25, 0.06, 0.65), white3d, (0, 0, 0), bevel=0.15, parent=card)
text3d('card_x', 'EN  FR', navy3d, (0, -0.06, 0), size=0.32, extrude=0.02, bevel=0.005, parent=card)
visible(card, T('how', word='french')); pop(card, T('how', word='french'), 1.0, dur=0.25)
tf = T('how', mark='f')
for o, x in ((person('you3', BRAND['sky'], (z - 1.6, 0.4, 0), True)[0], -1.6), (person('her3', BRAND['red'], (z + 2.0, 0.4, 0), False)[0], 2.0)):
    visible(o, tf)
    key_loc(o, tf, (z + x * 1.8, 0.2, 0)); key_loc(o, tf + 0.4, (z + x, 0.2, 0))
tab = rbox('table3', (2.6, 2.0, 0.9), table_m, (z + 0.3, -0.4, 0.45), bevel=0.12)
visible(tab, tf); pop(tab, tf, 1.0, dur=0.3)
key_loc(ph3, tf, (z + 0.3, -1.0, 2.0)); key_loc(ph3, tf + 0.45, (z + 0.3, -0.5, 1.05))
key_rot(ph3, tf, (0, 0, math.radians(8))); key_rot(ph3, tf + 0.45, (math.radians(-80), 0, 0))
key_scale(ph3, tf, 1.35); key_scale(ph3, tf + 0.45, 0.9)
for o in (msg, card):
    visible(o, T('how', word='help') if o is msg else T('how', word='french'), tf)

C('how', T('how'), d=7.0, tz=2.2); C('how', tf - 0.05, d=6.4, tz=2.2); C('how', tf + 0.3, d=8.4, tz=1.9, cz=4.6); C('how', END('how') - 0.05, d=7.8, tz=1.9, cz=4.6)

# ---------------------------------------------- 4. turns: bubble, phone answers aloud, back and forth
z = ZONE['turns']
person('you4', BRAND['sky'], (z - 1.6, 0.4, 0), True)
person('her4', BRAND['red'], (z + 2.0, 0.4, 0), False)
rbox('table4', (2.6, 2.0, 0.9), table_m, (z + 0.3, -0.4, 0.45), bevel=0.12)
ph4 = phone('ph4', (z + 0.3, -0.5, 1.05), 0.9)
ph4.rotation_euler = (math.radians(-80), 0, 0)
seq = [('HELLO!', -0.5, T('turns', word='take'), -1, white3d, navy3d),
       ('BONJOUR !', 0.3, T('turns', word='claude'), 1, sky3d, white3d),
       ('MERCI !', 0.9, T('turns', word='says'), 1, white3d, navy3d),
       ('THANK YOU!', 0.3, T('turns', mark='i') + 0.2, -1, sky3d, white3d)]
for i, (txt, x, t0, tail, m, tm) in enumerate(seq):
    t1 = seq[i + 1][2] if i + 1 < len(seq) else END('turns')
    e = bubble(f'tb{i}', txt, (z + x, -1.0, 3.55 if x != 0.3 else 2.5), w=2.0, h=0.8, m=m, tm=tm, tail=tail, size=0.36)
    visible(e, t0, t1); pop(e, t0, 1.0, dur=0.25)
    if x == 0.3:
        rings(f'rw{i}', (z + 0.3, -0.6, 1.4), t0, t1, n=2)

C('turns', T('turns'), d=8.4, tz=1.9, cz=4.6); C('turns', T('turns', mark='h'), d=7.6, tz=1.9, cz=4.4, dx=0.3); C('turns', END('turns') - 0.05, d=7.8, tz=1.9, cz=4.6, dx=-0.3)

# ---------------------------------------------- 5. catch: BETA, Pro / Max / Ultra, double-check
z = ZONE['catch']
beta = text3d('beta', 'BETA', red, (z + 0.2, -0.6, 3.2), size=1.05, extrude=0.35, bevel=0.06)
tbeta = T('catch', word='beta')
visible(beta, tbeta); pop(beta, tbeta, 1.0, dur=0.35)
qq = text3d('qq', '?', sky3d, (z + 0.3, -0.6, 1.9), size=3.0, extrude=0.4, bevel=0.06)
visible(qq, T('catch'), tbeta); pop(qq, T('catch'), 1.0, dur=0.3)
for i, (nm, w) in enumerate((('PRO', 'pro'), ('MAX', 'max'), ('ULTRA', 'ultra'))):
    e = empty(f'plan{i}', (z - 1.2 + i * 1.4, -0.8, 2.0))
    rbox(f'plan{i}_p', (1.3, 0.5, 0.7), navy3d, (0, 0, 0), bevel=0.4, parent=e)
    text3d(f'plan{i}_x', nm, white3d, (0, -0.3, -0.02), size=0.28, extrude=0.04, bevel=0.01, parent=e)
    tw = T('catch', word=w)
    visible(e, tw); pop(e, tw, 1.0, dur=0.25)
warn = empty('warn', (z + 0.3, -1.6, 0.0))
cyl('warn_c', 0.55, 0.25, yellow3d, (0, 0, 0), rot=(math.radians(90), 0, 0), parent=warn, bevel=0.06)
text3d('warn_x', '!', navy3d, (0, -0.2, 0), size=0.8, extrude=0.05, bevel=0.01, parent=warn)
tl_ = T('catch', mark='l')
visible(warn, tl_)
key_loc(warn, tl_, (z + 0.2, -1.6, -1.0)); key_loc(warn, tl_ + 0.3, (z + 0.2, -1.6, 0.8))
pop(warn, tl_, 1.0, dur=0.3)
C('catch', T('catch'), d=8.4); C('catch', END('catch') - 0.05, d=7.6)
jolt(cam, tbeta, amp=0.2)

# ---------------------------------------------- 6. ending: comment TRANSLATE, + FOLLOW
z = ZONE['ending']
pill = empty('tpill', (z + 0.2, -0.6, 2.8))
rbox('tpill_p', (3.7, 0.6, 1.0), white3d, (0, 0, 0), bevel=0.6, parent=pill)
text3d('tpill_x', 'TRANSLATE', sky3d, (0, -0.35, -0.04), size=0.56, extrude=0.08, bevel=0.015, parent=pill)
tm_ = T('ending', word='translate')
visible(pill, T('ending') + 0.05); pop(pill, T('ending') + 0.05, 1.0, dur=0.3)
key_scale(pill, tm_, 1.0); key_scale(pill, tm_ + 0.1, (1.08, 1.08, 0.9)); key_scale(pill, tm_ + 0.25, 1.0)
fol = empty('follow', (z + 0.2, -1.4, 1.3))
rbox('follow_p', (3.0, 0.4, 0.75), navy3d, (0, 0, 0), bevel=0.42, parent=fol)
text3d('follow_x', '+ FOLLOW', white3d, (0, -0.25, -0.02), size=0.46, extrude=0.04, bevel=0.01, parent=fol)
visible(fol, T('ending', mark='n')); pop(fol, T('ending', mark='n'), 1.0, dur=0.3)

C('ending', T('ending'), d=8.6); C('ending', END('ending'), d=7.8)

if '--stills' in args:
    ts = [float(x) for x in args[args.index('--stills') + 1].split(',')]
    os.makedirs(os.path.join(HERE, 'out3d/stills'), exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(F(t))
        bpy.context.scene.render.filepath = os.path.join(HERE, f'out3d/stills/t{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--render' in args:
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe = int(args[args.index('--to') + 1]) if '--to' in args else None
    st = int(args[args.index('--step') + 1]) if '--step' in args else 1
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe, st)
