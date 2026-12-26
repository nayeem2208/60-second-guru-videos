"""Blender build: Regular or premium? (26 Dec 2026). Cinematic style v2: golden-hour sky,
real ground, metallic cars, depth of field, low camera angles. No host, few 3D words."""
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
sc_ = reset(DUR, res=RES, samples=int(os.environ.get('SAMPLES', 10)))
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

# ---------------------------------------------------------------- environment: golden-hour sky + sun
world = sc_.world
nt = world.node_tree
bg = nt.nodes['Background']
try:
    sky = nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        pass
    sky.sun_elevation = D(9)
    sky.sun_rotation = D(205)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.25
except Exception as e:
    print('sky fallback', e)
    bg.inputs['Color'].default_value = hexrgb('#F7C59F')
    bg.inputs['Strength'].default_value = 0.8
sund = bpy.data.lights.new('sun', 'SUN')
sund.energy = 3.2
sund.angle = D(2.5)
sund.color = hexrgb('#FFD3A1')[:3]
sun = _link(bpy.data.objects.new('sun', sund))
sun.rotation_euler = (D(78), 0, D(25))
filld = bpy.data.lights.new('skyfill', 'SUN')
filld.energy = 0.6
filld.color = hexrgb('#9FC6FF')[:3]
fill = _link(bpy.data.objects.new('skyfill', filld))
fill.rotation_euler = (D(35), 0, D(-140))


def matx(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    return mat(name, color, rough=rough, metal=metal, coat=coat, emit=emit)


# asphalt ground with procedural grain
gm = bpy.data.materials.new('asphalt')
gm.use_nodes = True
g = gm.node_tree
p = g.nodes['Principled BSDF']
nz = g.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 8
ramp = g.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = hexrgb('#2B2E33'); ramp.color_ramp.elements[1].color = hexrgb('#4A4E55')
g.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
g.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
p.inputs['Roughness'].default_value = 0.78
bpy.ops.mesh.primitive_plane_add(size=1)
ground = bpy.context.active_object
ground.name = 'ground'; ground.scale = (700, 300, 1); ground.location = (150, 120, 0)
ground.data.materials.append(gm)

cam = camera(lens=32)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.2


def focus(t, dist):
    cam.data.dof.focus_distance = dist
    cam.data.dof.keyframe_insert('focus_distance', frame=F(t))


def jolt(obj, t, amp=0.15):
    bpy.context.scene.frame_set(F(t))
    base = obj.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))


ORDER = ['hook', 'octane', 'knock', 'needs', 'test', 'ending']
ZONE = {k: i * 80 for i, k in enumerate(ORDER)}

white = matx('whiteP', '#F4F6F8', rough=0.35, coat=0.3)
chrome = matx('chrome', '#D7DEE6', rough=0.08, metal=1.0)
steel = matx('steel', '#A9B3BE', rough=0.25, metal=1.0)
darkm = matx('dark', '#15181C', rough=0.45)
tint = matx('tint', '#0B0F14', rough=0.04, coat=1.0)
tyre = matx('tyreR', '#141414', rough=0.8)
red = matx('redP', '#D7261E', rough=0.22, metal=0.4, coat=1.0)
blue = matx('blueP', '#1E88E5', rough=0.22, metal=0.4, coat=1.0)
gold = matx('goldP', '#E8A317', rough=0.2, metal=0.8, coat=0.8)
green = matx('cash', '#3E9A4B', rough=0.55)
glowB = matx('glowB', '#6EC6FF', emit=4.0)
glowG = matx('glowG', '#FFC94D', emit=4.0)
glowW = matx('glowW', '#FFFFFF', emit=3.0)
glowR = matx('glowR', '#FF2A1A', emit=4.0)
fire = matx('fire', '#FF4A00', rough=0.4, emit=3.0)
fuelm = matx('fuelmist', '#7FD3FF', rough=0.3, emit=1.2)
concrete = matx('concrete', '#C9C4BC', rough=0.85)
lane = matx('lane', '#F2F2F2', rough=0.6)


def sedan(name, paint, loc=(0, 0, 0), heading=0.0, s=1.0, sporty=False, label=None, lmat=None):
    """A smoother car: about 4.4 m long along +X (sporty: lower, longer)."""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, heading)
    root.scale = (s, s, s)
    h = 0.75 if sporty else 1.0
    rbox(f'{name}_low', (4.5 if sporty else 4.3, 1.9, 0.75 * h + 0.15), paint, (0, 0, 0.62), bevel=0.36, parent=root)
    cab_l = 2.0 if sporty else 2.3
    rbox(f'{name}_cab', (cab_l, 1.66, 0.75 * h), tint, (-0.35 if sporty else -0.2, 0, 1.12 + 0.3 * h), bevel=0.32, parent=root)
    rbox(f'{name}_roof', (cab_l - 0.5, 1.5, 0.12), paint, (-0.45 if sporty else -0.3, 0, 1.12 + 0.68 * h), bevel=0.06, parent=root)
    for i, (x, y) in enumerate(((1.4, -0.9), (-1.35, -0.9), (1.4, 0.9), (-1.35, 0.9))):
        w = empty(f'{name}_w{i}', (x, y, 0.42), parent=root)
        cyl(f'{name}_t{i}', 0.42, 0.34, tyre, (0, 0, 0), (R90, 0, 0), parent=w, bevel=0.1)
        cyl(f'{name}_r{i}', 0.26, 0.36, chrome, (0, 0, 0), (R90, 0, 0), parent=w, bevel=0.03)
        for k in range(2):
            rbox(f'{name}_sp{i}{k}', (0.46, 0.05, 0.07), darkm, (0, -0.19 if y < 0 else 0.19, 0), rot=(0, D(90 * k), 0), bevel=0.01, parent=w)
    for j, y in enumerate((-0.62, 0.62)):
        rbox(f'{name}_hl{j}', (0.08, 0.42, 0.13), glowW, (2.18 if sporty else 2.1, y, 0.78), bevel=0.04, parent=root)
        rbox(f'{name}_tl{j}', (0.08, 0.42, 0.12), glowR, (-2.2 if sporty else -2.12, y, 0.86), bevel=0.04, parent=root)
    if label:
        text3d(f'{name}_lab', label, lmat or white, (-0.1, -0.97, 0.55), size=0.55, extrude=0.03, bevel=0.008,
               rot=(R90, 0, 0), parent=root)
    return root


def spin_wheels(car_root, t0, t1, turns):
    for i in range(4):
        w = bpy.data.objects[f'{car_root.name}_w{i}']
        key_rot(w, t0, (0, 0, 0)); key_rot(w, t1, (0, turns * 6.283, 0))


def pump(name, loc, s=1.0):
    """A modern fuel pump: white body, dark screen, three glowing grade buttons."""
    root = empty(name, loc); root.scale = (s, s, s)
    rbox(f'{name}_base', (1.5, 1.0, 0.25), concrete, (0, 0, 0.12), bevel=0.05, parent=root)
    rbox(f'{name}_b', (1.2, 0.7, 2.3), white, (0, 0, 1.4), bevel=0.12, parent=root)
    rbox(f'{name}_top', (1.3, 0.75, 0.35), blue, (0, 0, 2.7), bevel=0.1, parent=root)
    rbox(f'{name}_scr', (0.8, 0.06, 0.45), darkm, (0, -0.36, 2.05), bevel=0.04, parent=root)
    rbox(f'{name}_scrg', (0.7, 0.03, 0.3), glowB, (0, -0.39, 2.05), bevel=0.02, parent=root)
    for i, m in enumerate((glowB, glowB, glowG)):
        rbox(f'{name}_btn{i}', (0.28, 0.05, 0.22), m, ((i - 1) * 0.33, -0.37, 1.55), bevel=0.04, parent=root)
    rbox(f'{name}_hold', (0.18, 0.2, 0.5), darkm, (0.5, -0.42, 1.2), bevel=0.05, parent=root)
    return root


def canopy(name, x, y=4.0, w=14, d=8, h=5.2):
    root = empty(name, (x, y, 0))
    rbox(f'{name}_roof', (w, d, 0.5), white, (0, 0, h), bevel=0.1, parent=root)
    rbox(f'{name}_fas', (w + 0.1, d + 0.1, 0.35), blue, (0, 0, h - 0.05), bevel=0.05, parent=root)
    rbox(f'{name}_lite', (w - 1, d - 1, 0.04), glowW, (0, 0, h - 0.27), bevel=0.01, parent=root)
    for i, px in enumerate((-w / 3, w / 3)):
        rbox(f'{name}_col{i}', (0.5, 0.5, h), white, (px, 0, h / 2), bevel=0.1, parent=root)
    return root


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12)
    o = bpy.context.active_object
    o.name = name
    o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def nozzle(name, m, loc, s=1.0):
    root = empty(name, loc); root.scale = (s, s, s)
    rbox(f'{name}_grip', (0.35, 0.3, 1.0), m, (0, 0, 0), bevel=0.14, parent=root)
    rbox(f'{name}_head', (0.7, 0.34, 0.32), m, (0.25, 0, 0.55), bevel=0.12, parent=root)
    capsule(f'{name}_spout', 0.07, 0.9, chrome, (0.55, 0, 0.55), rot=(0, D(-70), 0), parent=root)
    torus(f'{name}_guard', 0.28, 0.05, darkm, (0.12, 0, 0.05), (R90, 0, 0), parent=root)
    capsule(f'{name}_hose', 0.09, 3.0, darkm, (0, 0, -0.5), parent=root)
    return root


def C(scene, t, d=8.0, cz=1.6, tz=1.4, dx=0.0, tx=None, ty=0.0, lens=None):
    z = ZONE[scene]
    cam_key(cam, t, (z + 0.2 + dx, -d + ty, cz), (z + 0.2 + (dx * 0.4 if tx is None else tx), ty, tz), lens=lens)


# ---------------------------------------------- 1. hook: station at golden hour, two nozzles face off, car behind
z = ZONE['hook']
canopy('canA', z + 0.2, y=5.0)
pump('pumpA1', (z - 2.6, 4.6, 0)); pump('pumpA2', (z + 3.4, 4.6, 0))
carA = sedan('carA', blue, (z + 0.6, 3.0, 0))
nzR = nozzle('nzReg', blue, (z - 0.6, -2.4, 1.7), s=0.9)
nzP = nozzle('nzPrem', gold, (z + 1.0, -2.4, 1.7), s=0.9)
nzP.scale = (-0.9, 0.9, 0.9)  # mirrored: spouts face each other
for k in range(0, 14):
    t = k * 0.4
    key_rot(nzR, t, (0, D(-10 + (6 if k % 2 else -6)), D(-25)))
    key_rot(nzP, t, (0, D(10 + (6 if k % 2 else -6)), D(25)))
key_loc(nzR, 0, (z - 0.95, -2.4, 1.35)); key_loc(nzR, 0.25, (z - 0.55, -2.4, 1.45))
key_loc(nzP, 0, (z + 1.35, -2.4, 1.35)); key_loc(nzP, 0.25, (z + 0.95, -2.4, 1.45))
tw = T('hook', word='more')
key_scale(nzP, tw, (-0.9, 0.9, 0.9)); key_scale(nzP, tw + 0.2, (-1.15, 1.15, 1.15)); key_scale(nzP, tw + 0.45, (-1.05, 1.05, 1.05))
for i in range(8):
    c = cyl(f'coin{i}', 0.18, 0.05, gold, (z + 1.0, -2.2, 2.3), rot=(R90, 0, 0), bevel=0.01)
    t0 = tw + i * 0.07
    visible(c, t0, END('hook'))
    a = -0.6 + i * 0.35
    key_loc(c, t0, (z + 1.0, -2.2, 2.3)); key_loc(c, t0 + 0.9, (z + 1.0 + 1.6 * math.cos(a), -2.6, 2.3 + 1.2 * math.sin(a + 1.2) - 0.4))
    key_rot(c, t0, (R90, 0, 0)); key_rot(c, t0 + 0.9, (R90 + i, i * 2, 0))
tf = T('hook', word='faster')
key_loc(carA, T('hook'), (z + 0.6, 3.0, 0)); key_loc(carA, tf - 0.1, (z + 0.6, 3.0, 0)); key_loc(carA, END('hook'), (z + 3.5, 3.0, 0))
spin_wheels(carA, tf - 0.1, END('hook'), 1.0)
C('hook', 0, d=5.4, cz=2.0, tz=1.75, dx=-0.3, tx=0.2); focus(0, 3.0)
C('hook', tf - 0.2, d=4.9, cz=1.8, tz=1.65, dx=0.3, tx=0.2); focus(tf - 0.2, 3.0)
C('hook', END('hook') - 0.05, d=5.2, cz=1.1, tz=1.3, dx=0.6, tx=1.0); focus(tf + 0.2, 8.0)
jolt(cam, 0.24, amp=0.12); jolt(cam, tw, amp=0.08)

# ---------------------------------------------- 2. octane: close dolly across a pump face, the 93 button lights up
z = ZONE['octane']
canopy('canB', z + 0.2, y=4.0)
pump('pumpB', (z + 0.2, 0, 0), s=1.6)
sedan('carB', red, (z - 4.2, 2.2, 0), heading=D(8))
glowG2 = matx('glowG2', '#FFC94D', emit=4.0)
btn93 = bpy.data.objects['pumpB_btn2']
btn93.data.materials[0] = glowG2
es = glowG2.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
td = T('octane', mark='d')
for tt, v in ((T('octane'), 2.0), (td, 2.0), (td + 0.1, 25.0), (td + 0.6, 8.0)):
    es.default_value = v; es.keyframe_insert('default_value', frame=F(tt))
oct3d = text3d('oct93', '93', gold, (z + 0.35, -1.3, 2.6), size=0.7, extrude=0.18, bevel=0.03)
visible(oct3d, td); pop(oct3d, td, 1.0, dur=0.3)
C('octane', T('octane'), d=4.4, cz=2.9, tz=2.6, dx=-1.0, tx=-0.2); focus(T('octane'), 3.7)
C('octane', td - 0.1, d=3.9, cz=2.8, tz=2.55, dx=0.1, tx=0.2)
C('octane', END('octane') - 0.05, d=3.5, cz=2.7, tz=2.5, dx=0.4, tx=0.3); focus(td, 3.6)
jolt(cam, td, amp=0.08)

# ---------------------------------------------- 3. knock: a dark engine room, cutaway cylinder, fuel explodes before the spark
z = ZONE['knock']
roomm = matx('room', '#0E1116', rough=0.7)
rbox('roomBack', (16, 0.4, 14), roomm, (z + 0.2, 5.0, 6), bevel=0.0)
rbox('roomFloor', (16, 14, 0.3), roomm, (z + 0.2, 0, 0.1), bevel=0.0)
rbox('roomL', (0.4, 14, 14), roomm, (z - 6.0, 0, 6), bevel=0.0)
rbox('roomR', (0.4, 14, 14), roomm, (z + 6.4, 0, 6), bevel=0.0)
rbox('roomTop', (16, 14, 0.4), roomm, (z + 0.2, 0, 9.0), bevel=0.0)
kl = bpy.data.lights.new('kKey', 'AREA'); kl.energy = 1100; kl.size = 3; kl.color = hexrgb('#BFD9FF')[:3]
kk = _link(bpy.data.objects.new('kKey', kl)); kk.location = (z - 2.5, -3.5, 7.0); kk.rotation_euler = (D(40), 0, D(-35))
kr = bpy.data.lights.new('kRim', 'AREA'); kr.energy = 700; kr.size = 2; kr.color = hexrgb('#FFB27A')[:3]
krr = _link(bpy.data.objects.new('kRim', kr)); krr.location = (z + 3.5, 3.0, 6.0); krr.rotation_euler = (D(-50), 0, D(140))
for side in (-1, 1):
    rbox(f'wall{side}', (0.3, 1.6, 3.6), steel, (z + 0.2 + side * 1.25, 0.3, 2.6), bevel=0.06)
rbox('headK', (2.9, 1.6, 0.5), steel, (z + 0.2, 0.3, 4.6), bevel=0.08)
plug = empty('plugK', (z + 0.2, 0.0, 5.0))
cyl('plugK_c', 0.2, 0.7, white, (0, 0, 0.25), parent=plug)
cyl('plugK_t', 0.08, 0.35, chrome, (0, 0, -0.3), parent=plug)
spk = sphere('sparkK', 0.14, glowW, (z + 0.2, 0.0, 4.25))
piston = empty('pistonK', (z + 0.2, 0.3, 1.4))
cyl('pistonK_b', 1.05, 0.9, chrome, (0, 0, 0), parent=piston, bevel=0.06)
for k in range(3):
    cyl(f'ring{k}', 1.06, 0.05, darkm, (0, 0, 0.25 - k * 0.15), parent=piston, bevel=0.0)
cyl('rodK', 0.22, 2.2, steel, (0, 0, -1.4), parent=piston)
tk0 = T('knock'); tsq = T('knock', word='squeezed'); tex = T('knock', word='explodes'); tsp = T('knock', word='spark'); tbg = T('knock', word='bang')
key_loc(piston, tk0, (z + 0.2, 0.3, 1.2)); key_loc(piston, tsq + 0.55, (z + 0.2, 0.3, 2.8)); key_loc(piston, tex + 0.05, (z + 0.2, 0.3, 2.9))
key_loc(piston, tex + 0.3, (z + 0.2, 0.3, 1.3))
for i in range(14):
    x = ((i * 37) % 9 - 4) * 0.2
    zz = 3.5 + ((i * 53) % 5) * 0.18
    s_ = sphere(f'mist{i}', 0.09, fuelm, (z + 0.2 + x, -0.2, zz))
    key_loc(s_, tk0, (z + 0.2 + x, -0.2, zz)); key_loc(s_, tsq + 0.55, (z + 0.2 + x * 0.8, -0.2, 3.6 + (zz - 3.5) * 0.5))
    visible(s_, tk0, tex + 0.05)
bm_ = sphere('boomK', 1.0, fire, (z + 0.2, -0.1, 3.7))
visible(bm_, tex, tex + 0.8)
key_scale(bm_, tex, 0.05); key_scale(bm_, tex + 0.15, (1.1, 0.7, 0.5)); key_scale(bm_, tex + 0.8, 0.01)
fl = bpy.data.lights.new('boomL', 'POINT'); fl.color = hexrgb('#FF8A30')[:3]; fl.shadow_soft_size = 0.5
flo = _link(bpy.data.objects.new('boomL', fl)); flo.location = (z + 0.2, -1.2, 3.7)
for tt, v in ((0, 0), (tex - 0.02, 0), (tex + 0.05, 3000), (tex + 0.6, 0), (tbg - 0.02, 0), (tbg + 0.05, 4500), (tbg + 0.7, 0)):
    fl.energy = v; fl.keyframe_insert('energy', frame=max(1, F(tt)))
visible(spk, tsp + 0.35, tsp + 0.65)
key_scale(spk, tsp + 0.35, 0.3); key_scale(spk, tsp + 0.45, 1.6); key_scale(spk, tsp + 0.65, 0.2)
bm2 = sphere('boomK2', 1.0, fire, (z + 0.2, -0.1, 3.7))
visible(bm2, tbg, tbg + 0.6)
key_scale(bm2, tbg, 0.05); key_scale(bm2, tbg + 0.12, (1.2, 0.7, 0.6)); key_scale(bm2, tbg + 0.6, 0.01)
C('knock', tk0, d=6.0, cz=3.4, tz=3.1, dx=-1.2, tx=0.0); focus(tk0, 6.0)
C('knock', tex - 0.1, d=5.0, cz=3.5, tz=3.3, dx=0.0, tx=0.2)
C('knock', END('knock') - 0.05, d=4.4, cz=3.6, tz=3.4, dx=0.8, tx=0.3); focus(tex, 4.8)
jolt(cam, tex, amp=0.14); jolt(cam, tbg, amp=0.22)

# ---------------------------------------------- 4. needs: a red sports car blasts past on a road at sunset, then ordinary cars at pumps
z = ZONE['needs']
for k in range(-6, 7):
    rbox(f'laneN{k}', (2.0, 0.18, 0.02), lane, (z + k * 4.0, 0.0, 0.01), bevel=0.0)
sp_ = sedan('sport', red, (z - 14, -1.6, 0), sporty=True)
tc = T('needs'); th = T('needs', mark='h'); ti = T('needs', mark='i')
key_loc(sp_, tc, (z - 9, -1.6, 0)); key_loc(sp_, th + 0.3, (z + 0.2, -1.6, 0)); key_loc(sp_, ti - 0.3, (z + 1.6, -1.6, 0)); key_loc(sp_, ti, (z + 14, -1.6, 0))
spin_wheels(sp_, tc, ti, 9)
tagP = text3d('needs93', '93', gold, (z + 0.2, -1.2, 2.6), size=0.9, extrude=0.2, bevel=0.03)
tpm = T('needs', word='premium')
visible(tagP, tpm, ti); pop(tagP, tpm, 1.0, dur=0.25)
canopy('canN', z + 0.2, y=9.0, w=16)
for i, (col, x) in enumerate((('#E9ECEF', -2.6), ('#9AA5B1', 0.4), ('#4A90D9', 3.4))):
    m = matx(f'pc{i}', col, rough=0.25, metal=0.5, coat=1.0)
    sedan(f'reg{i}', m, (z + x, 6.5, 0), heading=D(-90), s=0.9)
    pump(f'pumpN{i}', (z + x + 1.3, 8.0, 0))
lab87 = text3d('needs87', '87', blue, (z + 0.4, 4.0, 3.2), size=1.1, extrude=0.25, bevel=0.04)
visible(lab87, ti + 0.2); pop(lab87, ti + 0.2, 1.0, dur=0.3)
C('needs', tc, d=4.8, cz=0.7, tz=0.9, dx=-1.0, tx=-0.4); focus(tc, 3.4)
C('needs', ti - 0.3, d=4.2, cz=0.6, tz=0.95, dx=0.8, tx=1.4)
C('needs', ti + 0.05, d=6.5, cz=2.4, tz=2.0, dx=0.2, tx=0.3, ty=2.0); focus(ti + 0.05, 7.0)
C('needs', END('needs') - 0.05, d=6.0, cz=2.3, tz=2.0, dx=0.5, tx=0.5, ty=2.0)
jolt(cam, th + 0.25, amp=0.12); jolt(cam, ti, amp=0.1)

# ---------------------------------------------- 5. test: two cars race on a test track and finish side by side; then cash rains, $2.1B
z = ZONE['test']
for k in range(-8, 9):
    rbox(f'laneT{k}', (2.0, 0.18, 0.02), lane, (z + k * 4.0, 1.0, 0.01), bevel=0.0)
rbox('finish', (0.6, 6.0, 0.02), lane, (z + 3.0, 1.0, 0.012), bevel=0.0)
cA = sedan('c87', blue, (z - 6, -0.4, 0), label='87', lmat=white)
cB = sedan('c93', gold, (z - 6, 2.4, 0), label='93', lmat=darkm)
tk = T('test', mark='k'); tl = T('test', mark='l')
for c_ in (cA, cB):
    y = c_.location.y
    key_loc(c_, T('test'), (z - 3.2, y, 0)); key_loc(c_, tk + 0.6, (z + 3.0, y, 0)); key_loc(c_, tl - 0.05, (z + 3.4, y, 0))
    spin_wheels(c_, T('test'), tk + 0.6, 6)
eq = text3d('eqT', '=', white, (z + 3.4, -1.6, 2.8), size=1.3, extrude=0.25, bevel=0.04)
tng = T('test', word='gain')
visible(eq, tng, tl); pop(eq, tng, 1.0, dur=0.25)
zc = z + 30.2
bill = text3d('b21', '$2.1B', red, (zc, -0.6, 2.4), size=1.05, extrude=0.3, bevel=0.05)
tbn = T('test', word='billion')
visible(bill, tbn); pop(bill, tbn, 1.0, dur=0.3)
for i in range(26):
    bx = zc + ((i * 41) % 11 - 5) * 0.4
    by = ((i * 17) % 5) * 0.5 - 0.5
    b_ = rbox(f'cash{i}', (0.62, 0.3, 0.02), green, (bx, by, 7), bevel=0.01)
    t0 = tl + 0.1 + (i % 9) * 0.18
    visible(b_, t0)
    key_loc(b_, t0, (bx, by, 7.0)); key_loc(b_, t0 + 1.8, (bx + 0.3, by, 0.05 + (i % 4) * 0.02))
    key_rot(b_, t0, (i * 0.5, i * 0.3, i)); key_rot(b_, t0 + 1.8, (0, 0, i * 0.7))
C('test', T('test'), d=9.0, cz=2.4, tz=1.2, dx=-2.4, tx=-2.4); focus(T('test'), 7.5)
C('test', tk + 0.6, d=7.8, cz=2.6, tz=1.2, dx=3.2, tx=3.2)
C('test', tl - 0.05, d=7.8, cz=2.6, tz=1.3, dx=3.3, tx=3.3)
cam_key(cam, tl, (zc, -6.4, 2.6), (zc, 0, 1.9)); focus(tl, 6.2)
cam_key(cam, END('test') - 0.05, (zc + 0.2, -5.6, 2.3), (zc + 0.1, 0, 1.8))
jolt(cam, tng, amp=0.12); jolt(cam, tbn, amp=0.16)

# ---------------------------------------------- 6. ending: two big glossy buttons on the forecourt, pump behind
z = ZONE['ending']
canopy('canE', z + 0.2, y=6.0)
pump('pumpE', (z + 0.2, 4.0, 0), s=1.2)
for i, (txt, zz, m) in enumerate((('REGULAR', 2.75, blue), ('PREMIUM', 1.45, gold))):
    e = empty(f'btn{i}', (z + 0.2, -0.6, zz))
    rbox(f'btn{i}_p', (3.4, 0.5, 1.0), white, (0, 0, 0), bevel=0.45, parent=e)
    text3d(f'btn{i}_x', txt, m, (0, -0.3, -0.04), size=0.56, extrude=0.08, bevel=0.015, parent=e)
    tb2 = T('ending', word='regular' if i == 0 else 'premium')
    visible(e, T('ending') + 0.05); pop(e, T('ending') + 0.05 + i * 0.15, 1.0, dur=0.3)
    key_scale(e, tb2, 1.0); key_scale(e, tb2 + 0.12, (1.12, 1.12, 0.9)); key_scale(e, tb2 + 0.3, 1.0)
C('ending', T('ending'), d=7.6, cz=2.4, tz=2.0); focus(T('ending'), 7.0)
C('ending', END('ending'), d=6.9, cz=2.3, tz=2.0, dx=0.3)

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
