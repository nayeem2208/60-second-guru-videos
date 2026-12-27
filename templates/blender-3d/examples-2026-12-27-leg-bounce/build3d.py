"""Blender build: Should you stop? Why your leg bounces when you sit (27 Dec 2026).
Cinematic v2 look, indoor: warm room at golden hour, wood floor, glossy jeans legs under a desk,
x-ray leg with flowing blood cells, two arteries compared. No host."""
import sys, json, math, os
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy
from lib3d import *  # noqa
from lib3d import _finish, _link

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']
R90 = math.radians(90)
D = math.radians


def T(scene, mark=None, word=None, nth=0):
    s = SC[scene]
    if mark:
        return s['start'] + s['marks'][mark]
    if word:
        hits = [w for w in s['words'] if w['text'].lower().strip('.,?!%:\'') == word.lower()]
        return s['start'] + hits[nth]['start']
    return s['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


args = sys.argv
RES = tuple(int(x) for x in os.environ.get('RES', '540x960').split('x'))
sc_ = reset(DUR, res=RES, samples=int(os.environ.get('SAMPLES', 8)))
sc_.cycles.use_adaptive_sampling = True
sc_.cycles.adaptive_threshold = 0.05
sc_.cycles.max_bounces = 3
sc_.cycles.diffuse_bounces = 1
sc_.cycles.glossy_bounces = 1
sc_.cycles.transparent_max_bounces = 6
sc_.render.use_persistent_data = True
try:
    sc_.view_settings.view_transform = 'AgX'
    sc_.view_settings.look = 'AgX - Punchy'
except Exception as e:
    print('view fallback', e)

world = sc_.world
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = hexrgb('#F3D2B0')
bg.inputs['Strength'].default_value = 0.35
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 3.0; sund.angle = D(3); sund.color = hexrgb('#FFD3A1')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (D(62), 0, D(-35))
filld = bpy.data.lights.new('fill', 'SUN'); filld.energy = 0.7; filld.color = hexrgb('#A9CCFF')[:3]
fill = _link(bpy.data.objects.new('fill', filld)); fill.rotation_euler = (D(40), 0, D(150))


def matx(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    return mat(name, color, rough=rough, metal=metal, coat=coat, emit=emit)


def alpha_mat(name, color, a=0.3, emit=0.4):
    m = matx(name, color, rough=0.15, coat=0.5, emit=emit)
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a
    return m


white = matx('whiteP', '#F4F6F8', rough=0.35, coat=0.3)
jeans = matx('jeans', '#3D74B8', rough=0.55, coat=0.2)
jeansD = matx('jeansD', '#2C5A93', rough=0.6)
shoeW = matx('shoeW', '#F7F7F7', rough=0.3, coat=0.6)
soleR = matx('soleR', '#D7261E', rough=0.3, coat=0.8)
wood = matx('woodDesk', '#B57E4E', rough=0.35, coat=0.6)
woodD = matx('woodDark', '#6E4529', rough=0.4, coat=0.4)
chairM = matx('chairM', '#1E2A36', rough=0.3, coat=0.7)
chrome = matx('chrome', '#D7DEE6', rough=0.08, metal=1.0)
red = matx('redP', '#D7261E', rough=0.22, metal=0.3, coat=1.0)
blue = matx('blueP', '#1E88E5', rough=0.22, metal=0.3, coat=1.0)
gold = matx('goldP', '#E8A317', rough=0.2, metal=0.8, coat=0.8)
darkm = matx('dark', '#15181C', rough=0.45)
wallM = matx('wall', '#EADCCB', rough=0.9)
skyWall = matx('skyWall', '#7CC4F2', rough=0.9)
glowW = matx('glowW', '#FFF4E0', emit=3.0)
glowR = matx('glowR', '#FF3B2F', emit=3.5)
glowB = matx('glowB', '#6EC6FF', emit=3.0)
cellM = matx('cell', '#E0241B', rough=0.25, coat=1.0, emit=0.4)
xray = alpha_mat('xray', '#A8DBFF', a=0.22, emit=0.6)
tubeM = alpha_mat('tube', '#FF8A80', a=0.28, emit=0.3)

# wood floor material
fm = bpy.data.materials.new('floorWood'); fm.use_nodes = True
g = fm.node_tree; p = g.nodes['Principled BSDF']
wv = g.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 6
ramp = g.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = hexrgb('#8A5A36'); ramp.color_ramp.elements[1].color = hexrgb('#C99566')
g.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); g.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
p.inputs['Roughness'].default_value = 0.35
try:
    p.inputs['Coat Weight'].default_value = 0.4
except KeyError:
    pass

cam = camera(lens=32)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.4


def focus(t, dist):
    cam.data.dof.focus_distance = dist
    cam.data.dof.keyframe_insert('focus_distance', frame=F(t))


def jolt(obj, t, amp=0.15):
    bpy.context.scene.frame_set(F(t))
    base = obj.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12)
    o = bpy.context.active_object
    o.name = name; o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


ORDER = ['hook', 'why', 'sit', 'test', 'result', 'ending']
ZONE = {k: i * 60 for i, k in enumerate(ORDER)}
S = 2.0  # everything at 2x human size, so the camera sits close like the template


def room(name, x, wm=wallM, window=True, width=16):
    rbox(f'{name}_floor', (width, 34, 0.1), fm, (x, -4, -0.05), bevel=0.0)
    rbox(f'{name}_wall', (width, 0.3, 10), wm, (x, 4.2, 5), bevel=0.0)
    if window:
        rbox(f'{name}_win', (3.2, 0.1, 3.4), glowW, (x - 3.0, 4.0, 3.6), bevel=0.05)
        rbox(f'{name}_winb', (0.12, 0.12, 3.4), white, (x - 3.0, 3.95, 3.6), bevel=0.02)
        rbox(f'{name}_winc', (3.2, 0.12, 0.12), white, (x - 3.0, 3.95, 3.6), bevel=0.02)
        rbox(f'{name}_plant', (0.5, 0.5, 0.7), white, (x + 4.2, 3.2, 0.35), bevel=0.1)
        sphere(f'{name}_leaf', 0.6, matx('leaf', '#3E8E4B', rough=0.5), (x + 4.2, 3.2, 1.2), scale=(1, 1, 1.3))


def leg(name, loc, pants=jeans, parent=None):
    """Seated leg at 2x size. Origin = hip, thigh along +X, shin down from the knee."""
    root = empty(name, loc, parent=parent)
    capsule(f'{name}_th', 0.1 * S, 0.44 * S, pants, (0, 0, 0), rot=(0, D(-90), 0), parent=root)
    knee = empty(f'{name}_kn', (0.44 * S, 0, 0), parent=root)
    capsule(f'{name}_sh', 0.085 * S, 0.36 * S, pants, (0, 0, 0), parent=knee)
    rbox(f'{name}_cuff', (0.2 * S, 0.2 * S, 0.05 * S), jeansD, (0, 0, -0.38 * S), bevel=0.04, parent=knee)
    rbox(f'{name}_shoe', (0.32 * S, 0.13 * S, 0.1 * S), shoeW, (0.07 * S, 0, -0.43 * S), bevel=0.08, parent=knee)
    rbox(f'{name}_sole', (0.33 * S, 0.135 * S, 0.03 * S), soleR, (0.07 * S, 0, -0.485 * S), bevel=0.02, parent=knee)
    rbox(f'{name}_lace', (0.12 * S, 0.135 * S, 0.02 * S), soleR, (0.12 * S, 0, -0.375 * S), bevel=0.01, parent=knee)
    return root, knee


def bounce(root, knee, t0, t1, period=0.34, amp=7.0, still_from=None):
    t = t0; k = 0
    while t < t1:
        a = D(amp) if k % 2 else 0.0
        if still_from is not None and t >= still_from:
            a = 0.0
        key_rot(root, t, (0, -a, 0)); key_rot(knee, t, (0, a, 0))
        t += period / 2; k += 1
    key_rot(root, t1, (0, 0, 0)); key_rot(knee, t1, (0, 0, 0))


def seat_set(name, x, y=0.0, desk=True, chair=True):
    """Chair + two legs (+ desk). Returns (near_leg, far_leg) as (root, knee)."""
    hip = 0.5 * S
    if chair:
        rbox(f'{name}_seat', (0.55 * S, 0.62 * S, 0.06 * S), chairM, (x - 0.08 * S, y + 0.02, 0.37 * S), bevel=0.05)
        rbox(f'{name}_back', (0.06 * S, 0.6 * S, 0.5 * S), chairM, (x - 0.36 * S, y, 0.7 * S), bevel=0.04)
        cyl(f'{name}_post', 0.03 * S, 0.3 * S, chrome, (x - 0.08 * S, y, 0.2 * S))
        for i in range(5):
            a = i * 2 * math.pi / 5
            rbox(f'{name}_foot{i}', (0.3 * S, 0.04 * S, 0.03 * S), chrome, (x - 0.08 * S + 0.15 * S * math.cos(a), y + 0.15 * S * math.sin(a), 0.04 * S),
                 rot=(0, 0, a), bevel=0.01)
    rbox(f'{name}_hips', (0.3 * S, 0.5 * S, 0.22 * S), jeans, (x - 0.08 * S, y, hip + 0.02 * S), bevel=0.1)
    near = leg(f'{name}_L1', (x, y - 0.12 * S, hip))
    far = leg(f'{name}_L2', (x, y + 0.12 * S, hip))
    if desk:
        rbox(f'{name}_desk', (1.5 * S, 0.9 * S, 0.06 * S), wood, (x + 0.25 * S, y + 0.15 * S, 0.78 * S), bevel=0.03)
        for dx in (-0.6, 0.85):
            rbox(f'{name}_dleg{dx}', (0.05 * S, 0.05 * S, 0.76 * S), woodD, (x + (dx + 0.25) * S, y + 0.5 * S, 0.38 * S), bevel=0.01)
    return near, far


def C(scene, t, d=8.0, cz=1.6, tz=1.4, dx=0.0, tx=None, ty=0.0, lens=None):
    z = ZONE[scene]
    cam_key(cam, t, (z + dx, -d + ty, cz), (z + (dx * 0.4 if tx is None else tx), ty, tz), lens=lens)


# ---------------------------------------------- 1. hook: big bouncing knee under a desk, a red ? slams in
z = ZONE['hook']
room('rH', z)
nr, fr_ = seat_set('h', z - 0.4)
bounce(*nr, 0, END('hook') + 0.1, period=0.3, amp=8)
bounce(*fr_, 0, END('hook') + 0.1, period=0.42, amp=2.5)
q = text3d('qH', '?', red, (z + 0.85, -0.55, 1.5), size=0.5, extrude=0.25, bevel=0.04)
visible(q, 0.22); pop(q, 0.22, 1.0, dur=0.28)
for k in range(8):
    key_rot(q, 0.5 + k * 0.4, (R90, 0, D(12 if k % 2 else -12)))
tb = T('hook', mark='b')
stop = text3d('stopH', 'STOP?', red, (z + 0.5, -1.0, 1.75), size=0.42, extrude=0.12, bevel=0.02)
visible(stop, 99)
C('hook', 0, d=2.9, cz=0.95, tz=1.2, dx=1.0, tx=0.45); focus(0, 2.8)
C('hook', END('hook') - 0.05, d=2.5, cz=0.85, tz=1.15, dx=1.2, tx=0.5); focus(END('hook'), 2.5)
jolt(cam, 0.22, amp=0.1); jolt(cam, tb, amp=0.06)

# ---------------------------------------------- 2. why: wall clock spinning (boredom), phone buzzing (stress), knee speeds up
z = ZONE['why']
room('rW', z, window=False)
nw, fw = seat_set('w', z - 0.6)
td = T('why', mark='d')
bounce(*nw, T('why') - 0.1, td, period=0.36, amp=6)
bounce(*nw, td, END('why') + 0.1, period=0.22, amp=8)
bounce(*fw, T('why') - 0.1, END('why') + 0.1, period=0.5, amp=2)
clk = empty('clock', (z + 1.4, 3.9, 3.0)); clk.rotation_euler = (R90, 0, 0)
cyl('clk_face', 0.75, 0.12, white, (0, 0, 0), parent=clk)
torus('clk_rim', 0.75, 0.07, darkm, (0, 0, 0.0), parent=clk)
hm = empty('clk_hm', (0, 0, 0.09), parent=clk); rbox('clk_m', (0.06, 0.6, 0.03), darkm, (0, 0.27, 0), bevel=0.01, parent=hm)
hh = empty('clk_hh', (0, 0, 0.1), parent=clk); rbox('clk_h', (0.08, 0.4, 0.03), red, (0, 0.17, 0), bevel=0.01, parent=hh)
key_rot(hm, T('why'), (0, 0, 0)); key_rot(hm, END('why'), (0, 0, -6.283 * 3))
key_rot(hh, T('why'), (0, 0, 0)); key_rot(hh, END('why'), (0, 0, -6.283 * 0.25))
zzz = text3d('zzz', 'Zzz', blue, (z + 2.2, 3.6, 4.2), size=0.5, extrude=0.08, bevel=0.015)
tbo = T('why', word='boredom')
visible(zzz, tbo, END('why')); pop(zzz, tbo, 1.0)
ph = empty('phone', (z + 0.9, -0.2, 0.78 * S + 0.05))
rbox('ph_b', (0.5, 0.95, 0.06), darkm, (0, 0, 0), bevel=0.05, parent=ph)
rbox('ph_s', (0.44, 0.86, 0.02), glowR, (0, 0, 0.035), bevel=0.04, parent=ph)
ph.rotation_euler = (0, 0, D(20))
tst = T('why', word='stress')
visible(ph, tst - 0.05); pop(ph, tst - 0.05, 1.0, dur=0.2)
for k in range(10):
    key_rot(ph, tst + 0.1 + k * 0.06, (0, 0, D(20 + (5 if k % 2 else -5))))
C('why', T('why'), d=4.6, cz=1.6, tz=1.6, dx=0.6, tx=0.6); focus(T('why'), 4.4)
C('why', td - 0.1, d=4.0, cz=1.3, tz=1.3, dx=0.9, tx=0.5)
C('why', END('why') - 0.05, d=2.6, cz=0.9, tz=1.15, dx=1.1, tx=0.4); focus(END('why'), 2.7)
jolt(cam, tst, amp=0.06); jolt(cam, td, amp=0.08)

# ---------------------------------------------- 3. sit: sky-blue room, x-ray leg with blood cells that slow down
z = ZONE['sit']
room('rS', z, wm=skyWall, window=False)
xr = empty('xleg', (z - 1.0, 0, 0.5 * S))
capsule('x_th', 0.13 * S, 0.5 * S, xray, (0, 0, 0), rot=(0, D(-90), 0), parent=xr)
capsule('x_sh', 0.11 * S, 0.42 * S, xray, (0.5 * S, 0, 0), parent=xr)
rbox('x_shoe', (0.34 * S, 0.14 * S, 0.1 * S), shoeW, (0.57 * S, 0, -0.5 * S), bevel=0.08, parent=xr)
rbox('x_sole', (0.35 * S, 0.145 * S, 0.03 * S), soleR, (0.57 * S, 0, -0.555 * S), bevel=0.02, parent=xr)
capsule('art_th', 0.035 * S, 0.5 * S, glowR, (0, -0.02, 0), rot=(0, D(-90), 0), parent=xr)
capsule('art_sh', 0.03 * S, 0.42 * S, glowR, (0.5 * S, -0.02, 0), parent=xr)
rbox('x_seat', (0.7 * S, 0.7 * S, 0.06 * S), chairM, (z - 1.2, 0.0, 0.36 * S), bevel=0.05)
P0 = (z - 1.0, -0.12, 0.5 * S); P1 = (z - 1.0 + 0.5 * S, -0.12, 0.5 * S); P2 = (z - 1.0 + 0.5 * S, -0.12, 0.5 * S - 0.42 * S)
L1 = 0.5 * S; L2 = 0.42 * S; LT = L1 + L2


def path(u):
    u = u % LT
    if u < L1:
        return (P0[0] + u, P0[1], P0[2])
    return (P1[0], P1[1], P1[2] - (u - L1))


tsl = T('sit', word='slows')
for i in range(9):
    c_ = sphere(f'bc{i}', 0.06 * S, cellM, path(i * LT / 9), scale=(1, 0.45, 1))
    u = i * LT / 9
    t = T('sit') - 0.05
    while t <= END('sit') + 0.1:
        key_loc(c_, t, path(u))
        v = 1.6 if t < tsl else max(0.12, 1.6 - (t - tsl) * 1.4)
        u += v * 0.12; t += 0.12
C('sit', T('sit'), d=3.3, cz=1.2, tz=1.05, dx=-0.45, tx=-0.5); focus(T('sit'), 3.3)
C('sit', END('sit') - 0.05, d=2.7, cz=1.1, tz=1.05, dx=-0.3, tx=-0.45); focus(END('sit'), 2.7)
jolt(cam, T('sit', mark='e') + 0.3, amp=0.1)

# ---------------------------------------------- 4. test: a row of seated people (legs only), 3H clock, one leg taps 250/min
z = ZONE['test']
room('rT', z, window=False, width=40)
rows = []
for i in range(11):
    xx = z - 10 + i * 2.0
    rows.append(seat_set(f't{i}', xx, desk=False))
th3 = text3d('t3h', '3 HOURS', gold, (z - 0.2, 3.6, 2.7), size=0.8, extrude=0.15, bevel=0.02)
visible(th3, T('test', word='three'), T('test', mark='h') + 0.4); pop(th3, T('test', word='three'), 1.0)
th = T('test', mark='h'); ti = T('test', mark='i')
nt, ft = rows[5]
bounce(*nt, th, END('test') + 0.1, period=0.24, amp=9)
n250 = text3d('t250', '250', red, (z + 1.3, -0.6, 1.5), size=0.4, extrude=0.2, bevel=0.03)
tf = T('test', word='fifty')
visible(n250, tf); pop(n250, tf, 1.0)
tag = text3d('tmin', 'TAPS / MIN', white, (z + 1.3, -0.6, 1.26), size=0.13, extrude=0.05, bevel=0.01)
visible(tag, tf + 0.15); pop(tag, tf + 0.15, 1.0)
cam_key(cam, T('test'), (z - 5.0, -6.0, 1.0), (z - 1.5, 0, 1.75)); focus(T('test'), 7.0)
cam_key(cam, th - 0.3, (z - 2.5, -5.6, 1.0), (z - 0.5, 0, 1.6))
cam_key(cam, th + 0.6, (z + 1.3, -3.6, 1.0), (z + 0.75, 0, 1.15)); focus(th + 0.6, 3.6)
cam_key(cam, ti, (z + 1.35, -3.3, 0.9), (z + 0.8, 0, 1.1))
cam_key(cam, END('test') - 0.05, (z + 1.45, -2.7, 0.75), (z + 0.85, 0, 0.95)); focus(ti, 2.7)
jolt(cam, tf, amp=0.08)

# ---------------------------------------------- 5. result: two arteries side by side; still one narrows, tapping one widens
z = ZONE['result']
room('rR', z, wm=skyWall, window=False)
tw = T('result', word='worse'); tbt = T('result', word='better')
arts = []
for j, (xx, col) in enumerate(((-1.15, '#8E9AA6'), (1.15, '#E0241B'))):
    a = empty(f'art{j}', (z + xx, 0, 0.3))
    cyl(f'art{j}_w', 0.42, 2.5, tubeM, (0, 0, 1.25), parent=a, seg=40, bevel=0.0)
    torus(f'art{j}_r1', 0.42, 0.04, red, (0, 0, 2.5), parent=a)
    torus(f'art{j}_r0', 0.42, 0.04, red, (0, 0, 0.0), parent=a)
    arts.append(a)
    for i in range(7):
        c_ = sphere(f'rc{j}{i}', 0.17, cellM, (z + xx, 0, 0.5), scale=(1, 1, 0.45))
        u = i * 3.0 / 7; t = T('result') - 0.05
        while t <= END('result') + 0.1:
            key_loc(c_, t, (z + xx + 0.12 * math.sin(i * 1.7), 0, 0.45 + (u % 2.1)))
            if j == 0:
                v = 1.2 if t < tw else 0.25
            else:
                v = 1.2 if t < tbt else 3.2
            u += v * 0.12; t += 0.12
key_scale(arts[0], tw, 1.0); key_scale(arts[0], tw + 0.5, (0.55, 0.55, 1.0))
key_scale(arts[1], tbt, 1.0); key_scale(arts[1], tbt + 0.25, (1.45, 1.45, 1.0)); key_scale(arts[1], tbt + 0.45, (1.3, 1.3, 1.0))
for k in range(6):
    key_scale(arts[1], tbt + 0.6 + k * 0.4, (1.38, 1.38, 1.0) if k % 2 else (1.28, 1.28, 1.0))
dn = empty('dn', (z - 1.15, -0.8, 3.3)); bpy.ops.mesh.primitive_cone_add(radius1=0.4, depth=0.6)
o = bpy.context.active_object; o.parent = dn; o.rotation_euler = (math.pi, 0, 0); _finish(o, red)
up = empty('up', (z + 1.15, -0.8, 3.3)); bpy.ops.mesh.primitive_cone_add(radius1=0.4, depth=0.6)
o = bpy.context.active_object; o.parent = up; _finish(o, blue)
visible(dn, tw); pop(dn, tw + 0.05, 1.0); visible(up, tbt); pop(up, tbt + 0.05, 1.0)
C('result', T('result'), d=7.0, cz=2.4, tz=2.55); focus(T('result'), 7.2)
C('result', tbt - 0.1, d=6.7, cz=2.4, tz=2.55, dx=0.2)
C('result', END('result') - 0.05, d=6.3, cz=2.3, tz=2.55, dx=0.3); focus(tbt, 6.4)
jolt(cam, tw, amp=0.07); jolt(cam, tbt, amp=0.12)

# ---------------------------------------------- 6. ending: legs bouncing under the desk, YES / NO buttons pop in front
z = ZONE['ending']
room('rE', z)
ne, fe = seat_set('e', z - 0.6)
bounce(*ne, T('ending') - 0.1, END('ending') + 0.1, period=0.3, amp=8)
bounce(*fe, T('ending') - 0.1, END('ending') + 0.1, period=0.44, amp=3)
tm = T('ending', mark='m')
for i, (txt, xx, m) in enumerate((('YES', -0.95, blue), ('NO', 0.95, red))):
    e = empty(f'btn{i}', (z + 0.42 + xx * 0.6, -0.3, 2.2))
    rbox(f'btn{i}_p', (1.0, 0.35, 0.58), white, (0, 0, 0), bevel=0.27, parent=e)
    text3d(f'btn{i}_x', txt, m, (0, -0.2, -0.02), size=0.33, extrude=0.08, bevel=0.015, parent=e)
    visible(e, tm); pop(e, tm + i * 0.12, 1.0, dur=0.3)
    tw_ = T('ending', word='yes' if i == 0 else 'no', nth=0 if i == 0 else 1)
    key_scale(e, tw_, 1.0); key_scale(e, tw_ + 0.12, (1.15, 1.15, 0.9)); key_scale(e, tw_ + 0.3, 1.0)
C('ending', T('ending'), d=2.7, cz=0.9, tz=1.15, dx=0.9, tx=0.4); focus(T('ending'), 2.7)
C('ending', tm - 0.2, d=4.4, cz=1.6, tz=1.75, dx=0.4, tx=0.4); focus(tm - 0.2, 4.0)
C('ending', END('ending'), d=4.1, cz=1.6, tz=1.75, dx=0.45, tx=0.4)

if '--stills' in args:
    ts = [float(x) for x in args[args.index('--stills') + 1].split(',')]
    os.makedirs(os.path.join(HERE, 'out3d/stills'), exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(F(t))
        bpy.context.scene.render.filepath = os.path.join(HERE, f'out3d/stills/t{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--render' in args:
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe_ = int(args[args.index('--to') + 1]) if '--to' in args else None
    st = int(args[args.index('--step') + 1]) if '--step' in args else 1
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe_, st)
