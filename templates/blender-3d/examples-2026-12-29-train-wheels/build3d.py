"""Blender build: Sneaky cones. Why train wheels don't need a steering wheel (29 Dec 2026).
Fun-first cinematic look: golden-hour field, a cute glossy train with googly eyes, a giant red steering wheel
that wobbles and bonks, wheelsets whose wheels pop into cones, a loop of track. NO TEXT in 3D (owner, 29 Dec):
every word and number is in the 2D layer."""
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
sc_.render.use_persistent_data = True
try:
    sc_.view_settings.view_transform = 'AgX'
    sc_.view_settings.look = 'AgX - Punchy'
except Exception as e:
    print('view fallback', e)

world = sc_.world
nt = world.node_tree
bg = nt.nodes['Background']
try:
    sky = nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        pass
    sky.sun_elevation = D(12)
    sky.sun_rotation = D(205)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.3
except Exception as e:
    print('sky fallback', e)
    bg.inputs['Color'].default_value = hexrgb('#F7C59F')
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 3.4; sund.angle = D(2.5); sund.color = hexrgb('#FFD3A1')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (D(62), 0, D(30))
filld = bpy.data.lights.new('fill', 'SUN'); filld.energy = 0.8; filld.color = hexrgb('#9FC6FF')[:3]
fill = _link(bpy.data.objects.new('fill', filld)); fill.rotation_euler = (D(40), 0, D(-140))


def matx(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    return mat(name, color, rough=rough, metal=metal, coat=coat, emit=emit)


def noise_mat(name, c0, c1, scale=40, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    return m


grass = noise_mat('grass', '#4E8A3A', '#8DBE58', scale=25)
gravel = noise_mat('gravel', '#6E6A66', '#A9A39C', scale=90)
steel = matx('steel', '#C9D1DA', rough=0.18, metal=1.0)
wheelM = matx('wheelM', '#9AA3AD', rough=0.22, metal=1.0)
sleeperM = matx('sleeper', '#7A5235', rough=0.6)
bodyB = matx('bodyB', '#1565C0', rough=0.2, metal=0.2, coat=1.0)
white = matx('whiteP', '#F4F6F8', rough=0.3, coat=0.6)
red = matx('redP', '#B5121B', rough=0.2, metal=0.2, coat=1.0)
yellow = matx('yel', '#FFC83D', rough=0.25, coat=1.0)
glass = matx('glassD', '#1B2633', rough=0.05, metal=0.3, coat=1.0)
black = matx('blackP', '#111317', rough=0.3, coat=0.8)
darkm = matx('dark', '#2A2E35', rough=0.4)
glowR = matx('glowR', '#FF3B2F', emit=3.0)
glowB = matx('glowB', '#57B8FF', emit=3.0)
glowY = matx('glowY', '#FFD54F', emit=3.5)
skyWall = matx('skyWall', '#7CC4F2', rough=0.9, emit=0.3)
floorL = matx('floorL', '#EAF4FB', rough=0.6)

bpy.ops.mesh.primitive_plane_add(size=1)
ground = bpy.context.active_object; ground.name = 'ground'; ground.scale = (900, 400, 1); ground.location = (200, 150, -0.02)
ground.data.materials.append(grass)

cam = camera(lens=32)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8


def focus(t, dist):
    cam.data.dof.focus_distance = dist
    cam.data.dof.keyframe_insert('focus_distance', frame=F(t))


def jolt(obj, t, amp=0.15):
    bpy.context.scene.frame_set(F(t))
    base = obj.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=10)
    o = bpy.context.active_object
    o.name = name; o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def cone(name, r1, r2, depth, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=48):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, vertices=seg)
    o = bpy.context.active_object
    o.name = name; o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def squash(obj, t, base=1.0):
    for dt, s in ((0, (base, base, base)), (0.06, (base * 1.2, base * 1.2, base * 0.75)), (0.14, (base * 0.9, base * 0.9, base * 1.12)),
                  (0.22, (base * 1.04, base * 1.04, base * 0.97)), (0.3, (base, base, base))):
        key_scale(obj, t + dt, s)


G = 1.5  # track gauge (rail centres) in this toy world


def straight_track(name, x, y0, y1, z=0.0):
    L = y1 - y0; yc = (y0 + y1) / 2
    rbox(f'{name}_bal', (G + 1.4, L, 0.12), gravel, (x, yc, z + 0.03), bevel=0.05)
    for s in (-1, 1):
        rbox(f'{name}_r{s}', (0.09, L, 0.12), steel, (x + s * G / 2, yc, z + 0.2), bevel=0.02)
    n = int(L / 0.7)
    for i in range(n):
        rbox(f'{name}_sl{i}', (G + 0.7, 0.22, 0.08), sleeperM, (x, y0 + 0.35 + i * 0.7, z + 0.12), bevel=0.02)


def loop_track(name, c, R):
    cx, cy = c
    torus(f'{name}_bal', R, 1.0, gravel, (cx, cy, 0.0), seg=128).scale = (1, 1, 0.1)
    for s in (-1, 1):
        torus(f'{name}_r{s}', R + s * G / 2, 0.06, steel, (cx, cy, 0.2), seg=160)
    n = int(2 * math.pi * R / 0.7)
    for i in range(n):
        a = i * 2 * math.pi / n
        rbox(f'{name}_sl{i}', (G + 0.7, 0.22, 0.08), sleeperM, (cx + R * math.cos(a), cy + R * math.sin(a), 0.12),
             rot=(0, 0, a), bevel=0.02)


def wheelset(name, loc, r_in=0.47, r_out=0.45, parent=None, axle_m=steel, stripe=True, W=0.36):
    """Two wheels on one solid axle, axle along local X. r_in = tread radius next to the flange (inside),
    r_out = outside edge. Returns (root, spin) where spin rotates about X."""
    root = empty(name, loc, parent=parent)
    spin = empty(f'{name}_spin', (0, 0, 0), parent=root)
    ax = cyl(f'{name}_ax', 0.08, G + 0.2, axle_m, (0, 0, 0), rot=(0, R90, 0), parent=spin, seg=24)
    for s in (-1, 1):
        # wheel centred at x = s*G/2; inside (fat) faces the track centre
        cone(f'{name}_w{s}', r_in, r_out, W, wheelM, (s * G / 2, 0, 0), rot=(0, D(90 * s), 0), parent=spin)
        cyl(f'{name}_fl{s}', r_in + 0.09, 0.05, wheelM, (s * (G / 2 - W / 2 - 0.02), 0, 0), rot=(0, R90, 0), parent=spin, seg=48)
        cyl(f'{name}_hub{s}', 0.14, 0.06, red, (s * (G / 2 + W / 2 + 0.01), 0, 0), rot=(0, R90, 0), parent=spin, seg=24)
        if stripe:
            rbox(f'{name}_st{s}', (0.03, 0.06, r_out * 0.8), white, (s * (G / 2 + W / 2 + 0.03), 0, r_out * 0.45), bevel=0.01, parent=spin)
    return root, spin


def roll(spin, t0, t1, rate=6.0, wobble=0.0):
    t = t0; a = 0.0
    while t <= t1 + 0.01:
        key_rot(spin, t, (a, D(wobble * math.sin(t * 25)) if wobble else 0, 0))
        a -= rate * 0.25; t += 0.25


def googly(name, parent, loc, s=1.0):
    e = empty(name, loc, parent=parent)
    sphere(f'{name}_w', 0.24 * s, white, (0, 0, 0), parent=e)
    pu = empty(f'{name}_pe', (0, -0.17 * s, 0), parent=e)
    sphere(f'{name}_p', 0.11 * s, black, (0, 0, 0), parent=pu)
    return pu


def train(name, loc, rotz=0.0, steering=False):
    """Cute loco, front facing -Y. Returns (root, pupils, wheel_spins, steer)."""
    root = empty(name, loc); root.rotation_euler = (0, 0, rotz)
    rbox(f'{name}_chassis', (1.9, 4.2, 0.35), darkm, (0, 0, 0.75), bevel=0.08, parent=root)
    rbox(f'{name}_body', (1.8, 2.6, 1.35), bodyB, (0, 0.55, 1.6), bevel=0.35, parent=root)
    rbox(f'{name}_cab', (1.85, 1.4, 1.9), bodyB, (0, 1.45, 1.9), bevel=0.3, parent=root)
    rbox(f'{name}_roof', (2.0, 1.6, 0.18), white, (0, 1.45, 2.92), bevel=0.08, parent=root)
    rbox(f'{name}_win', (1.9, 0.9, 0.6), glass, (0, 1.45, 2.25), bevel=0.12, parent=root)
    rbox(f'{name}_stripe', (1.84, 2.62, 0.16), white, (0, 0.55, 1.35), bevel=0.05, parent=root)
    cyl(f'{name}_chim', 0.22, 0.6, red, (0, -0.35, 2.5), parent=root, seg=24)
    rbox(f'{name}_nose', (1.7, 0.4, 0.9), red, (0, -0.9, 1.35), bevel=0.2, parent=root)
    pl = googly(f'{name}_eL', root, (-0.45, -1.08, 1.85))
    pr = googly(f'{name}_eR', root, (0.45, -1.08, 1.85))
    rbox(f'{name}_bump', (1.95, 0.25, 0.25), black, (0, -2.05, 0.75), bevel=0.08, parent=root)
    spins = []
    for i, yy in enumerate((-1.3, 1.3)):
        _, sp = wheelset(f'{name}_ws{i}', (0, yy, 0.47), parent=root, stripe=False)
        spins.append(sp)
    steer = None
    if steering:
        steer = empty(f'{name}_steer', (0, -2.35, 2.25), parent=root)
        cyl(f'{name}_scol', 0.06, 1.2, darkm, (0, 0.4, -0.6), rot=(D(-30), 0, 0), parent=steer, seg=16)
        sw = empty(f'{name}_swheel', (0, 0, 0), parent=steer); sw.rotation_euler = (R90, 0, 0)
        torus(f'{name}_srim', 0.85, 0.09, red, (0, 0, 0), parent=sw)
        for k in range(3):
            a = k * 2 * math.pi / 3
            rbox(f'{name}_ssp{k}', (0.85, 0.1, 0.06), red, (0.42 * math.cos(a), 0.42 * math.sin(a), 0), rot=(0, 0, a), bevel=0.02, parent=sw)
        cyl(f'{name}_shub', 0.18, 0.12, yellow, (0, 0, 0), parent=sw, seg=24)
        steer = (steer, sw)
    return root, (pl, pr), spins, steer


def look(pupils, t, dx=0.0, dz=0.0):
    for p in pupils:
        key_loc(p, t, (dx, -0.17, dz))


ORDER = ['hook', 'problem', 'cone', 'curve', 'ending']
ZONE = {k: i * 120 for i, k in enumerate(ORDER)}


def C(scene, t, d=8.0, cz=1.6, tz=1.4, dx=0.0, tx=None, ty=0.0, lens=None, xoff=0.0):
    z = ZONE[scene] + xoff
    cam_key(cam, t, (z + dx, -d + ty, cz), (z + (dx * 0.4 if tx is None else tx), ty, tz), lens=lens)


# ---------------------------------------------- 1. hook: train charging at camera with a giant wobbling steering wheel
z = ZONE['hook']
straight_track('tH', z, -30, 60)
tr, pup, spins, (st, sw) = train('trH', (z, 6.0, 0), steering=True)
key_loc(tr, 0, (z, 3.4, 0)); key_loc(tr, END('hook') + 0.1, (z, 1.6, 0))
for sp in spins:
    roll(sp, 0, END('hook') + 0.1, rate=7)
for k in range(int(END('hook') / 0.18) + 2):
    key_rot(tr, k * 0.18, (0, D(1.6 if k % 2 else -1.6), 0))
for k in range(int(END('hook') / 0.12) + 2):
    key_rot(sw, k * 0.12, (R90, D(35 * math.sin(k * 1.3)), 0))
squash(st, 0.22, 1.0)
tb = T('hook', mark='b')
look(pup, 0, 0.0, 0.0); look(pup, 0.5, -0.07, 0.0); look(pup, 1.0, 0.07, 0.0); look(pup, 1.5, 0.0, 0.0)
look(pup, tb - 0.05, 0.0, 0.0); look(pup, tb + 0.1, -0.09, 0.04); look(pup, tb + 0.9, 0.09, 0.04); look(pup, END('hook'), -0.09, 0.04)
C('hook', 0, d=3.6, cz=1.2, tz=2.1, dx=0.9, tx=0.0); focus(0, 5.2)
C('hook', END('hook') - 0.05, d=3.4, cz=1.1, tz=2.1, dx=0.7, tx=0.0); focus(END('hook'), 3.6)
jolt(cam, 0.22, amp=0.12); jolt(cam, tb, amp=0.06)

# ---------------------------------------------- 2. problem: one solid axle, wheels spin together; on a bend the outer path is longer
z = ZONE['problem']
straight_track('tP', z, -20, 30)
ws, wsp = wheelset('wsP', (z, 0, 0.71), r_in=0.5, r_out=0.48)
tp0 = T('problem'); te = T('problem', mark='e'); tsol = T('problem', word='solid'); tsame = T('problem', mark='d')
roll(wsp, tp0, te + 0.2, rate=5)
glowAx = cyl('axGlow', 0.1, G + 0.1, glowY, (z, 0, 0.71), rot=(0, R90, 0), seg=24)
visible(glowAx, tsol, tsol + 1.4)
# the bend: a curve of track off to the side, two glowing paths, the outer one longer
BC = (z + 40, 6.0); BR = 5.0
loop_track('tB', BC, BR)
tbend = T('problem', word='bend'); tout = T('problem', word='outer'); tawk = T('problem', word='awkward')
for j, (rr, m, tt) in enumerate(((BR + G / 2, glowR, tout), (BR - G / 2, glowB, tbend + 0.3))):
    for i in range(14):
        a = D(-90) + i * D(9)
        d_ = sphere(f'path{j}_{i}', 0.09, m, (BC[0] + rr * math.cos(a), BC[1] + rr * math.sin(a), 0.32))
        visible(d_, tt + i * 0.05)
wb = empty('wsBend', (BC[0], BC[1], 0))
wsb, wsbs = wheelset('wsB', (0, -BR, 0.71), r_in=0.5, r_out=0.48, parent=wb)
wsb.rotation_euler = (0, 0, R90)
key_rot(wb, tbend - 0.1, (0, 0, 0)); key_rot(wb, END('problem') + 0.1, (0, 0, D(55)))
roll(wsbs, tbend - 0.1, tawk, rate=5)
# awkward: the wheelset shudders and scrubs (sparks)
for k in range(10):
    key_rot(wsb, tawk + k * 0.05, (D(4 if k % 2 else -4), 0, R90))
for i in range(8):
    sp_ = sphere(f'spark{i}', 0.05, glowY, (0.9 + 0.1 * i, -0.3 - 0.08 * i, 0.25), parent=wsb)
    visible(sp_, tawk + 0.05 * i, tawk + 0.6 + 0.05 * i)
C('problem', tp0, d=3.6, cz=1.2, tz=1.25, dx=1.4, tx=0.0); focus(tp0, 3.9)
C('problem', tbend - 0.15, d=3.2, cz=1.1, tz=1.2, dx=1.2, tx=0.0); focus(tbend - 0.15, 3.4)
cam_key(cam, tbend - 0.05, (BC[0] + 1.5, BC[1] - BR - 5.5, 4.6), (BC[0] + 1.2, BC[1] - BR + 1.6, 0.4)); focus(tbend - 0.05, 6.5)
cam_key(cam, END('problem') - 0.05, (BC[0] + 2.8, BC[1] - BR - 4.8, 4.4), (BC[0] + 2.0, BC[1] - BR + 1.8, 0.4))
jolt(cam, tsol, amp=0.05); jolt(cam, tawk, amp=0.12)

# ---------------------------------------------- 3. cone: sky-blue studio; normal wheelset pops into exaggerated cones (boing)
z = ZONE['cone']
rbox('cBack', (40, 0.2, 30), skyWall, (z, 5, 3), bevel=0.0)
rbox('cFloor', (40, 30, 0.1), floorL, (z, -5, 0.0), bevel=0.0)
tc0 = T('cone'); tcone = T('cone', word='cones'); tfat = T('cone', word='fatter'); tthin = T('cone', word='thinner')
holder = empty('cHold', (z, 0, 1.7)); holder.scale = (1.2, 1.2, 1.2)
w1, w1s = wheelset('wsC1', (0, 0, 0), r_in=0.5, r_out=0.48, parent=holder)
w2, w2s = wheelset('wsC2', (0, 0, 0), r_in=0.78, r_out=0.3, parent=holder, W=0.5)
visible(w1, tc0 - 0.1, tcone - 0.05); visible(w2, tcone - 0.05)
pop(w2, tcone - 0.05, 1.0, dur=0.35, overshoot=1.3)
squash(w2, tcone + 0.35, 1.0)
key_rot(holder, tc0, (0, 0, D(-10))); key_rot(holder, END('cone'), (0, 0, D(10)))
for k in range(int((END('cone') - tc0) / 0.3) + 1):
    key_loc(holder, tc0 + k * 0.3, (z, 0, 1.7 + (0.06 if k % 2 else 0)))
roll(w1s, tc0, tcone, rate=3); roll(w2s, tcone, END('cone') + 0.1, rate=1.6)
gF = torus('ringFat', 0.75, 0.04, glowR, (z - 0.58, 0, 1.7), rot=(0, R90, 0))
gF2 = torus('ringFat2', 0.75, 0.04, glowR, (z + 0.58, 0, 1.7), rot=(0, R90, 0))
gT = torus('ringThin', 0.37, 0.04, glowB, (z - 0.92, 0, 1.7), rot=(0, R90, 0))
gT2 = torus('ringThin2', 0.37, 0.04, glowB, (z + 0.92, 0, 1.7), rot=(0, R90, 0))
for o in (gF, gF2):
    visible(o, tfat); pop(o, tfat, 1.0)
for o in (gT, gT2):
    visible(o, tthin); pop(o, tthin, 1.0)
C('cone', tc0, d=4.6, cz=2.6, tz=2.3, dx=1.7, tx=0.15); focus(tc0, 4.9)
C('cone', END('cone') - 0.05, d=4.2, cz=2.5, tz=2.25, dx=1.4, tx=0.1); focus(END('cone'), 4.4)
jolt(cam, tc0 + 0.05, amp=0.06); jolt(cam, tcone, amp=0.12)

# ---------------------------------------------- 4. curve: cone wheelset on a loop, slides out, contact points glow, then the train steers itself
z = ZONE['curve']
LC = (z, 7.0); LR = 6.0
loop_track('tL', LC, LR)
tq0 = T('curve'); tsl = T('curve', word='slides'); tfp = T('curve', word='fat'); ttp = T('curve', word='thin')
tmore = T('curve', word='more'); tst = T('curve', word='steers')
piv = empty('curPiv', (LC[0], LC[1], 0))
wc, wcs = wheelset('wsCur', (0, -LR, 0.62), r_in=0.62, r_out=0.36, parent=piv)
wc.rotation_euler = (0, 0, 0)
# outward on this loop = -Y (away from the centre) in the pivot's frame; the axle runs along X, so turn it radial
wc.rotation_euler = (0, 0, R90)
key_loc(wc, tsl, (0, -LR, 0.62)); key_loc(wc, tsl + 0.5, (0, -LR - 0.22, 0.62))
for k in range(4):
    key_rot(wc, tsl + 0.5 + k * 0.1, (D(3 if k % 2 else -3), 0, R90))
key_rot(wc, tsl + 0.95, (0, 0, R90))
key_rot(piv, tq0, (0, 0, D(-6))); key_rot(piv, tmore, (0, 0, D(6))); key_rot(piv, tst - 0.2, (0, 0, D(40)))
roll(wcs, tq0, tst, rate=4)
cO = torus('cOut', 0.62, 0.05, glowR, (0, 0, 0), parent=wc); cO.location = (-0.6, 0, 0); cO.rotation_euler = (0, R90, 0)
cI = torus('cIn', 0.38, 0.05, glowB, (0, 0, 0), parent=wc); cI.location = (0.9, 0, 0); cI.rotation_euler = (0, R90, 0)
visible(cO, tfp); pop(cO, tfp, 1.0); visible(cI, ttp); pop(cI, ttp, 1.0)
trC, pupC, spC, _ = train('trC', (0, 0, 0))
pivT = empty('curPivT', (LC[0], LC[1], 0))
trC.parent = pivT; trC.location = (LR, 0, 0); trC.rotation_euler = (0, 0, 0)
visible(trC, tst - 0.25)
key_rot(pivT, tst - 0.25, (0, 0, D(5))); key_rot(pivT, END('curve') + 0.1, (0, 0, D(-40)))
for sp in spC:
    roll(sp, tst - 0.25, END('curve') + 0.1, rate=6)
look(pupC, tst, 0.08, 0.03); look(pupC, tst + 0.6, -0.08, 0.03)
cam_key(cam, tq0, (LC[0] + 1.3, LC[1] - LR - 5.0, 3.3), (LC[0] - 0.4, LC[1] - LR + 0.2, 1.3)); focus(tq0, 5.4)
cam_key(cam, tmore, (LC[0] + 1.6, LC[1] - LR - 4.6, 3.1), (LC[0] + 0.1, LC[1] - LR + 0.1, 1.25)); focus(tmore, 5.0)
cam_key(cam, tst - 0.3, (LC[0] + 1.6, LC[1] - LR - 4.6, 3.1), (LC[0] + 0.1, LC[1] - LR + 0.1, 1.25))
cam_key(cam, tst - 0.2, (LC[0] + 12.5, LC[1] - 9.0, 5.6), (LC[0] + 5.0, LC[1] - 1.8, 2.2)); focus(tst - 0.2, 10.0)
cam_key(cam, END('curve') - 0.05, (LC[0] + 11.0, LC[1] - 10.5, 5.4), (LC[0] + 4.4, LC[1] - 3.2, 2.2))
jolt(cam, tsl, amp=0.08); jolt(cam, tmore, amp=0.06); jolt(cam, tst - 0.2, amp=0.1)

# ---------------------------------------------- 5. ending: the train loops happily; the steering wheel drops from the sky and bounces away
z = ZONE['ending']
EC = (z, 7.0); ER = 6.0
loop_track('tE', EC, ER)
tn0 = T('ending'); tsn = T('ending', word='sneaky'); tl = T('ending', mark='l')
trE, pupE, spE, _ = train('trE', (0, 0, 0))
pivE = empty('endPiv', (EC[0], EC[1], 0))
trE.parent = pivE; trE.location = (ER, 0, 0)
key_rot(pivE, tn0, (0, 0, D(-60))); key_rot(pivE, END('ending') + 0.1, (0, 0, D(-125)))
for sp in spE:
    roll(sp, tn0, END('ending') + 0.1, rate=6)
for k in range(int((END('ending') - tn0) / 0.7) + 1):
    look(pupE, tn0 + k * 0.7, 0.08 if k % 2 else -0.08, 0.04)
swE = empty('swDrop', (EC[0] - 1.2, EC[1] - ER - 1.6, 9.0))
torus('swd_rim', 0.85, 0.09, red, (0, 0, 0), parent=swE)
for k in range(3):
    a = k * 2 * math.pi / 3
    rbox(f'swd_sp{k}', (0.85, 0.1, 0.06), red, (0.42 * math.cos(a), 0.42 * math.sin(a), 0), rot=(0, 0, a), bevel=0.02, parent=swE)
cyl('swd_hub', 0.18, 0.12, yellow, (0, 0, 0), parent=swE, seg=24)
ty = tn0 + 0.3
for i, (dt, pos) in enumerate(((0, (EC[0] - 1.2, EC[1] - ER - 1.6, 9.0)), (0.45, (EC[0] - 1.3, EC[1] - ER - 1.7, 0.12)), (0.75, (EC[0] - 1.6, EC[1] - ER - 1.9, 1.4)),
                                (1.05, (EC[0] - 1.9, EC[1] - ER - 2.1, 0.12)), (1.3, (EC[0] - 2.1, EC[1] - ER - 2.2, 0.5)), (1.5, (EC[0] - 2.2, EC[1] - ER - 2.3, 0.12)))):
    key_loc(swE, ty + dt, pos)
key_rot(swE, ty, (D(20), D(30), 0)); key_rot(swE, ty + 1.5, (D(90), D(200), D(40))); key_rot(swE, ty + 2.4, (D(90), D(200), D(40)))
cam_key(cam, tn0, (EC[0] + 1.0, EC[1] - ER - 9.0, 4.6), (EC[0] + 0.2, EC[1] - ER + 0.6, 2.6)); focus(tn0, 9.5)
cam_key(cam, tl, (EC[0] + 0.4, EC[1] - ER - 8.6, 4.5), (EC[0] - 0.4, EC[1] - ER + 0.6, 2.7))
cam_key(cam, END('ending'), (EC[0] - 0.2, EC[1] - ER - 8.4, 4.5), (EC[0] - 0.8, EC[1] - ER + 0.6, 2.7))
jolt(cam, ty + 0.45, amp=0.12); jolt(cam, ty + 1.05, amp=0.06)

# ================================================================ LOOK PASS (owner, 29 Dec 2026)
# procedural modeling + instancing, procedural textures, emissive lights, planar reflection, layered fog, motion blur.
# (bloom and the colour grade are applied on the frames in make_clips.py; Cycles path-traces the light, so no bake step)
import random
random.seed(7)
sc_.render.use_motion_blur = True
sc_.cycles.transparent_max_bounces = 12
sc_.render.motion_blur_shutter = 0.5

# procedural textures: wood-grain sleepers, scratched steel, painted body with roughness variation
def wood_grain(m, c0, c1):
    g = m.node_tree; p = g.nodes['Principled BSDF']
    w = g.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 6; w.inputs['Distortion'].default_value = 8
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(w.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.25
    g.links.new(w.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
def scratches(m, scale=120, strength=0.08):
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 12
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength
    g.links.new(n.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = p.inputs['Roughness'].default_value * 0.6
    mr.inputs['To Max'].default_value = p.inputs['Roughness'].default_value * 1.8 + 0.05
    g.links.new(n.outputs['Fac'], mr.inputs['Value']); g.links.new(mr.outputs['Result'], p.inputs['Roughness'])
wood_grain(sleeperM, '#5E3B22', '#9A6A43')
for m_ in (steel, wheelM):
    scratches(m_, 140, 0.06)
for m_ in (bodyB, red):
    scratches(m_, 30, 0.02)

# planar reflection: mirror-gloss studio floor in the cone shot
pf = floorL.node_tree.nodes['Principled BSDF']; pf.inputs['Roughness'].default_value = 0.04; pf.inputs['Metallic'].default_value = 0.2

# procedural modeling: one grass tuft, one tree, one signal post, built in code and instanced hundreds of times
def joined(name, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    return o
grassB = matx('grassBlade', '#5E9E3A', rough=0.6)
tuft_parts = []
for k in range(5):
    a = k * 2 * math.pi / 5
    tuft_parts.append(cone(f'_tb{k}', 0.035, 0.0, 0.42 + 0.08 * (k % 3), grassB, (0.07 * math.cos(a), 0.07 * math.sin(a), 0.2),
                           rot=(D(14) * math.sin(a), D(14) * math.cos(a), 0), seg=5))
TUFT = joined('TUFT', tuft_parts); TUFT.location = (-999, -999, -50)
leaf = noise_mat('leafN', '#2F6B2A', '#6FA544', scale=8, rough=0.6)
barkM = matx('bark', '#5A3B26', rough=0.8)
tree_parts = [cyl('_tt', 0.18, 1.6, barkM, (0, 0, 0.8), seg=10), cone('_tf1', 1.3, 0.0, 2.4, leaf, (0, 0, 2.6), seg=10),
              cone('_tf2', 1.0, 0.0, 2.0, leaf, (0, 0, 3.6), seg=10)]
TREE = joined('TREE', tree_parts); TREE.location = (-999, -999, -50)
for o in (TUFT, TREE):
    for sl in o.data.materials:
        pass
def inst(src, name, loc, rz=0.0, s=1.0):
    o = _link(bpy.data.objects.new(name, src.data)); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s)
    return o
def scatter(tag, cx, cy, keep_out, n_grass=260, n_tree=26, spread=14, tree_r=(18, 40)):
    for i in range(n_grass):
        x = cx + random.uniform(-spread, spread); y = cy + random.uniform(-spread * 0.6, spread * 1.4)
        if keep_out(x, y):
            continue
        inst(TUFT, f'{tag}_g{i}', (x, y, 0), random.uniform(0, 6.28), random.uniform(0.7, 1.5))
    for i in range(n_tree):
        a = random.uniform(D(20), D(160)); r = random.uniform(*tree_r)
        inst(TREE, f'{tag}_t{i}', (cx + r * math.cos(a), cy + r * math.sin(a), 0), random.uniform(0, 6.28), random.uniform(0.8, 1.6))
glowG = matx('glowG', '#45FF7A', emit=4.0)
def signal(name, loc, lamp=glowR):
    e = empty(name, loc)
    cyl(f'{name}_pole', 0.06, 2.6, darkm, (0, 0, 1.3), parent=e, seg=12)
    rbox(f'{name}_head', (0.36, 0.3, 0.75), black, (0, 0, 2.75), bevel=0.08, parent=e)
    sphere(f'{name}_l1', 0.1, lamp, (0, -0.16, 2.92), parent=e); sphere(f'{name}_l2', 0.1, glowG, (0, -0.16, 2.6), parent=e)
    return e
# layered haze cards = cheap exponential-style fog: each card adds a little sky colour, so far things fade
hazeM = alpha_m = matx('haze', '#F3DCC0', rough=1.0, emit=0.6)
_hg = hazeM.node_tree; _hp = _hg.nodes['Principled BSDF']
_htc = _hg.nodes.new('ShaderNodeTexCoord'); _hsep = _hg.nodes.new('ShaderNodeSeparateXYZ')
_hg.links.new(_htc.outputs['Generated'], _hsep.inputs['Vector'])
_hmr = _hg.nodes.new('ShaderNodeMapRange'); _hmr.inputs['From Min'].default_value = 0.5; _hmr.inputs['From Max'].default_value = 0.85
_hmr.inputs['To Min'].default_value = 0.2; _hmr.inputs['To Max'].default_value = 0.0
_hg.links.new(_hsep.outputs['Y'], _hmr.inputs['Value']); _hg.links.new(_hmr.outputs['Result'], _hp.inputs['Alpha'])
def haze(tag, cx, cy, rz=0.0):
    for k, dy in enumerate((16, 26, 40, 60)):
        bpy.ops.mesh.primitive_plane_add(size=1)
        o = bpy.context.active_object; o.name = f'{tag}_hz{k}'
        o.scale = (160, 40, 1); o.rotation_euler = (R90, 0, rz)
        o.location = (cx - dy * math.sin(rz), cy + dy * math.cos(rz), -14)
        o.data.materials.append(hazeM)

# emissive headlights on every loco
for o in list(bpy.data.objects):
    if o.name.endswith('_nose') and o.parent is not None:
        for sx in (-0.55, 0.55):
            sphere(f'{o.name}_hl{sx}', 0.12, glowY, (sx, -0.22, -0.15), parent=o)

zh = ZONE['hook']
scatter('sH', zh, 4, lambda x, y: abs(x - zh) < 1.7)
signal('sigH1', (zh - 2.3, 9.0, 0)); signal('sigH2', (zh + 2.4, 16.0, 0), glowR)
haze('hzH', zh, 4)
zp = ZONE['problem']
scatter('sP', zp, 3, lambda x, y: abs(x - zp) < 1.7, n_grass=160)
scatter('sB', BC[0], BC[1] - 2, lambda x, y: abs(math.hypot(x - BC[0], y - BC[1]) - BR) < 1.6)
signal('sigB', (BC[0] + BR + 1.6, BC[1] - 1.5, 0))
haze('hzP', zp, 4); haze('hzB', BC[0], BC[1])
for tag, (cx, cy), RR in (('sL', LC, LR), ('sE', EC, ER)):
    scatter(tag, cx, cy - 2, lambda x, y, cx=cx, cy=cy, RR=RR: abs(math.hypot(x - cx, y - cy) - RR) < 1.6, n_grass=320)
    signal(f'{tag}_sig', (cx + RR + 1.7, cy - 2.0, 0)); signal(f'{tag}_sig2', (cx - RR - 1.7, cy + 1.0, 0))
    haze(f'hz{tag}', cx, cy)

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
    st_ = int(args[args.index('--step') + 1]) if '--step' in args else 1
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe_, st_)
