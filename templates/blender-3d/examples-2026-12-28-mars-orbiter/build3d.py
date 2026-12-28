"""Blender build: Lost over one unit. NASA's Mars Climate Orbiter (28 Dec 2026).
Cinematic v2 look in space: starfield, a gold-foil probe with a solar wing, a big textured Mars with a
glowing atmosphere, sky-blue "turn" sets for the units mix-up and the ending. No host."""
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

# ---------------------------------------------------------------- starfield world
world = sc_.world
wt = world.node_tree
bg = wt.nodes['Background']
tc = wt.nodes.new('ShaderNodeTexCoord')
vor = wt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 60
wt.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
lt = wt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.09
wt.links.new(vor.outputs['Distance'], lt.inputs[0])
mix = wt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
mix.inputs['A'].default_value = hexrgb('#060B1A'); mix.inputs['B'].default_value = (14, 14, 16, 1)
wt.links.new(lt.outputs[0], mix.inputs['Factor'])
wt.links.new(mix.outputs['Result'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.0

sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 5.0; sund.angle = D(2); sund.color = hexrgb('#FFE6C4')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (D(55), D(-25), D(-50))
filld = bpy.data.lights.new('fill', 'SUN'); filld.energy = 1.0; filld.color = hexrgb('#7FA8FF')[:3]
fill = _link(bpy.data.objects.new('fill', filld)); fill.rotation_euler = (D(60), 0, D(140))


def matx(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    return mat(name, color, rough=rough, metal=metal, coat=coat, emit=emit)


def alpha_mat(name, color, a=0.3, emit=0.4):
    m = matx(name, color, rough=0.15, coat=0.5, emit=emit)
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a
    return m


white = matx('whiteP', '#F4F6F8', rough=0.3, coat=0.5)
gold = matx('foil', '#E2A93B', rough=0.35, metal=0.45, coat=0.6, emit=0.12)
goldB = matx('foilHook', '#E2A93B', rough=0.35, metal=0.45, coat=0.6, emit=0.12)
goldC = matx('foilCrash', '#E2A93B', rough=0.35, metal=0.45, coat=0.6)
goldC.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = hexrgb('#FF7A1A')
panel = matx('panel', '#1A3F8F', rough=0.15, metal=0.6, coat=1.0)
panelL = matx('panelLine', '#C9D6E8', rough=0.3, metal=0.8)
chrome = matx('chrome', '#D7DEE6', rough=0.08, metal=1.0)
darkm = matx('dark', '#1A1E24', rough=0.4)
red = matx('redP', '#D7261E', rough=0.22, metal=0.3, coat=1.0)
blue = matx('blueP', '#1E88E5', rough=0.22, metal=0.3, coat=1.0)
yellow = matx('yel', '#FFC83D', rough=0.25, coat=1.0)
skyWall = matx('skyWall', '#7CC4F2', rough=0.9, emit=0.35)
glowW = matx('glowW', '#FFFFFF', emit=3.0)
glowB = matx('glowB', '#6EC6FF', emit=3.0)
glowR = matx('glowR', '#FF3B2F', emit=3.0)
fireM = matx('fire', '#FF8A2A', emit=4.0)
puffM = alpha_mat('puff', '#FFFFFF', a=0.35, emit=1.2)
atmoM = alpha_mat('atmo', '#FF9A5A', a=0.12, emit=0.5)
earthM = matx('earth', '#2F7DD6', rough=0.4, coat=0.5)
landM = matx('land', '#4CAF50', rough=0.6)


def planet_mat(name, c0, c1, c2, scale=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    r = g.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c2)
    e = r.color_ramp.elements.new(0.5); e.color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    bm = g.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.35
    g.links.new(n.outputs['Fac'], bm.inputs['Height']); g.links.new(bm.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.8
    return m


marsM = planet_mat('mars', '#7A2E17', '#C1542A', '#E08A4A', scale=3.5)

cam = camera(lens=32)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 4.0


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
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=10)
    o = bpy.context.active_object
    o.name = name; o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def probe(name, loc, s=1.0, body=gold):
    """Mars-Climate-Orbiter-like probe: gold box body, one long solar wing, white dish, nozzles."""
    root = empty(name, loc)
    rbox(f'{name}_b', (1.1 * s, 0.9 * s, 1.3 * s), body, (0, 0, 0), bevel=0.08 * s, parent=root)
    rbox(f'{name}_top', (1.12 * s, 0.92 * s, 0.08 * s), chrome, (0, 0, 0.66 * s), bevel=0.02 * s, parent=root)
    cyl(f'{name}_arm', 0.05 * s, 0.7 * s, chrome, (0.85 * s, 0, 0.2 * s), rot=(0, R90, 0), parent=root)
    w = empty(f'{name}_wing', (1.2 * s, 0, 0.2 * s), parent=root)
    rbox(f'{name}_p', (2.6 * s, 0.05 * s, 1.05 * s), panel, (1.3 * s, 0, 0), bevel=0.02 * s, parent=w)
    for i in range(1, 5):
        rbox(f'{name}_pl{i}', (0.03 * s, 0.06 * s, 1.05 * s), panelL, (i * 0.52 * s, -0.005, 0), bevel=0.005, parent=w)
    rbox(f'{name}_ph', (2.6 * s, 0.06 * s, 0.03 * s), panelL, (1.3 * s, -0.005, 0), bevel=0.005, parent=w)
    dish = empty(f'{name}_dish', (-0.35 * s, -0.2 * s, 0.95 * s), parent=root)
    bpy.ops.mesh.primitive_cone_add(radius1=0.5 * s, radius2=0.05 * s, depth=0.22 * s, vertices=40)
    o = bpy.context.active_object; o.parent = dish; o.rotation_euler = (D(-60), 0, 0); _finish(o, white)
    cyl(f'{name}_mast', 0.03 * s, 0.4 * s, chrome, (-0.35 * s, -0.1 * s, 0.75 * s), parent=root)
    noz = []
    for k, (nx, ny) in enumerate(((-0.35, -0.3), (0.35, -0.3), (-0.35, 0.3), (0.35, 0.3))):
        bpy.ops.mesh.primitive_cone_add(radius1=0.12 * s, radius2=0.05 * s, depth=0.2 * s, vertices=20)
        o = bpy.context.active_object; o.parent = root; o.location = (nx * s, ny * s, -0.75 * s); _finish(o, darkm)
        noz.append((nx * s, ny * s, -0.86 * s))
    return root, noz


PUFFN = [0]


def puff(root, nloc, t, size=0.5):
    PUFFN[0] += 1
    p = sphere(f'puff{PUFFN[0]}', 0.5, puffM, nloc, parent=root)
    visible(p, t, t + 0.45)
    key_scale(p, t, 0.05); key_scale(p, t + 0.4, size)
    key_loc(p, t, nloc); key_loc(p, t + 0.4, (nloc[0], nloc[1], nloc[2] - size * 1.2))
    return p


ORDER = ['hook', 'trip', 'units', 'error', 'crash', 'ending']
ZONE = {k: i * 90 for i, k in enumerate(ORDER)}


def C(scene, t, d=8.0, cz=1.6, tz=1.4, dx=0.0, tx=None, ty=0.0, lens=None):
    z = ZONE[scene]
    cam_key(cam, t, (z + dx, -d + ty, cz), (z + (dx * 0.4 if tx is None else tx), ty, tz), lens=lens)


def backdrop(name, x, m=skyWall, y=5.0):
    rbox(f'{name}_bd', (40, 0.2, 30), m, (x, y, 3), bevel=0.0)


# ---------------------------------------------- 1. hook: big spinning probe in front of Mars, red $125M slams in
z = ZONE['hook']
sphere('marsH', 11, marsM, (z + 7, 32, -4), seg=64)
sphere('marsHa', 11.4, atmoM, (z + 7, 32, -4), seg=64)
pr, nz = probe('pH', (z - 0.2, 0, 2.55), s=0.85, body=goldB)
pr.rotation_euler = (D(10), D(-8), D(-25))
key_rot(pr, 0, (D(10), D(-8), D(-25))); key_rot(pr, END('hook'), (D(18), D(6), D(40)))
for i, tt in enumerate((0.0, 0.9, 2.0, 3.0, 4.6)):
    puff(pr, nz[i % 4], tt, size=0.45)
m125 = text3d('m125', '$125M', white, (z, -0.4, 0.75), size=0.72, extrude=0.22, bevel=0.03)
visible(m125, 0.22); pop(m125, 0.22, 1.0, dur=0.28)
tb = T('hook', mark='b')
q = text3d('qH', '?', red, (z + 1.45, -0.6, 2.9), size=0.75, extrude=0.25, bevel=0.04)
visible(q, tb + 0.4); pop(q, tb + 0.4, 1.0, dur=0.28)
for k in range(5):
    key_rot(q, tb + 0.7 + k * 0.35, (R90, 0, D(14 if k % 2 else -14)))
C('hook', 0, d=6.2, cz=3.4, tz=3.35, dx=0.7, tx=0.3); focus(0, 6.2)
C('hook', END('hook') - 0.05, d=5.4, cz=3.2, tz=3.25, dx=0.1, tx=0.2); focus(END('hook'), 5.3)
jolt(cam, 0.22, amp=0.14); jolt(cam, tb + 0.4, amp=0.07)

# ---------------------------------------------- 2. trip: Earth to Mars, the probe flies along a dotted arc, gold 1999
z = ZONE['trip']
ea = empty('earth', (z - 1.75, 0, 1.0))
sphere('earth_s', 0.62, earthM, (0, 0, 0), parent=ea, seg=48)
for k, (lx, lz, sx) in enumerate(((0.25, 0.25, 0.3), (-0.2, -0.15, 0.25), (0.1, -0.4, 0.2))):
    sphere(f'earth_l{k}', sx, landM, (lx, -0.45, lz), scale=(1, 0.35, 0.8), parent=ea)
key_rot(ea, T('trip'), (0, 0, 0)); key_rot(ea, END('trip'), (0, 0, D(80)))
ma = empty('marsT', (z + 1.75, 0.5, 1.2))
sphere('marsT_s', 0.75, marsM, (0, 0, 0), parent=ma, seg=48)
key_rot(ma, T('trip'), (0, 0, 0)); key_rot(ma, END('trip'), (0, 0, D(-60)))


def arc(u):
    x = z - 1.75 + 3.5 * u
    zz = 1.0 + 0.2 * u + 1.6 * math.sin(math.pi * u)
    return (x, 0.25 * u, zz)


t0 = T('trip'); t1 = END('trip')
for i in range(17):
    u = (i + 0.5) / 17
    dsp = sphere(f'dot{i}', 0.045, glowW, arc(u))
    visible(dsp, t0 + 0.2 + u * (t1 - t0 - 0.6))
pt, nzt = probe('pT', arc(0.08), s=0.3)
tt_ = t0
while tt_ <= t1 + 0.05:
    u = 0.08 + 0.84 * (tt_ - t0) / (t1 - t0)
    key_loc(pt, tt_, arc(u))
    key_rot(pt, tt_, (0, D(-30 * math.cos(math.pi * u)), D(30) + (tt_ - t0) * 0.6))
    tt_ += 0.25
y99 = text3d('y1999', '1999', yellow, (z, 0.3, 3.85), size=0.85, extrude=0.18, bevel=0.025)
visible(y99, t0 + 0.05); pop(y99, t0 + 0.05, 1.0)
tnine = T('trip', word='nine')
n9 = text3d('n9', '9 MONTHS', white, (z, -0.3, -0.35), size=0.42, extrude=0.08, bevel=0.015)
visible(n9, tnine); pop(n9, tnine, 1.0)
C('trip', t0, d=7.4, cz=2.5, tz=2.6, dx=-0.3, tx=0.0); focus(t0, 7.4)
C('trip', t1 - 0.05, d=6.9, cz=2.3, tz=2.5, dx=0.35, tx=0.1); focus(t1, 6.8)
jolt(cam, t0 + 0.05, amp=0.08); jolt(cam, tnine, amp=0.05)

# ---------------------------------------------- 3. units: sky-blue set, LB block (blue) vs N block (red), a number card flies across
z = ZONE['units']
backdrop('bU', z)
rbox('uFloor', (40, 30, 0.1), matx('uFl', '#EAF4FB', rough=0.6), (z, -5, -0.05), bevel=0.0)
tc_ = T('units', word='catch'); tpo = T('units', word='pounds'); tme = T('units', word='metric')
tsw = T('units', word='software')
lb = empty('lbBlk', (z - 1.15, 0, 1.0))
rbox('lb_b', (1.5, 1.5, 1.5), blue, (0, 0, 0), bevel=0.22, parent=lb)
text3d('lb_t', 'lb', white, (0, -0.8, 0.0), size=0.9, extrude=0.08, bevel=0.015, parent=lb)
nb = empty('nBlk', (z + 1.15, 0, 1.0))
rbox('n_b', (1.5, 1.5, 1.5), red, (0, 0, 0), bevel=0.22, parent=nb)
text3d('n_t', 'N', white, (0, -0.8, 0.0), size=0.95, extrude=0.08, bevel=0.015, parent=nb)
visible(lb, T('units') + 0.15); pop(lb, T('units') + 0.15, 1.0, dur=0.3)
visible(nb, tc_); pop(nb, tc_, 1.0, dur=0.3)
key_scale(lb, tpo - 0.1, 1.0); key_scale(lb, tpo + 0.05, (1.15, 1.15, 0.85)); key_scale(lb, tpo + 0.25, 1.0)
for k in range(6):
    key_rot(lb, tpo + 0.3 + k * 0.5, (0, 0, D(10 if k % 2 else -10)))
card = empty('card', (z - 1.15, -0.6, 2.25))
rbox('card_b', (0.95, 0.08, 0.55), white, (0, 0, 0), bevel=0.06, parent=card)
text3d('card_t', '123', blue, (0, -0.06, 0), size=0.3, extrude=0.04, bevel=0.008, parent=card)
tr_ = T('units', word='read')
visible(card, tr_ - 0.4); pop(card, tr_ - 0.4, 1.0, dur=0.2)
key_loc(card, tr_ - 0.1, (z - 1.15, -0.6, 2.25)); key_loc(card, tme - 0.05, (z + 1.15, -0.6, 2.25))
key_rot(card, tr_ - 0.1, (0, 0, 0)); key_rot(card, tme - 0.05, (0, D(360), 0))
qm = text3d('qU', '?', red, (z, -0.7, 2.75), size=0.7, extrude=0.2, bevel=0.03)
visible(qm, tme + 0.15); pop(qm, tme + 0.15, 1.0)
key_scale(nb, tme, 1.0); key_scale(nb, tme + 0.12, (1.15, 1.15, 0.85)); key_scale(nb, tme + 0.3, 1.0)
C('units', T('units'), d=7.6, cz=2.5, tz=2.7, dx=0.0, tx=0.0); focus(T('units'), 7.6)
C('units', END('units') - 0.05, d=6.8, cz=2.4, tz=2.6, dx=0.15, tx=0.0); focus(END('units'), 6.6)
jolt(cam, T('units') + 0.05, amp=0.1); jolt(cam, tme, amp=0.1)

# ---------------------------------------------- 4. error: thruster puffs, planned blue path vs a red path drifting low, red x4.45
z = ZONE['error']
te0 = T('error'); te1 = END('error'); tfour = T('error', word='four'); tti = T('error', word='tiny')
sphere('marsE', 1.6, marsM, (z + 4.5, 14, 2.4), seg=48)
pe, nze = probe('pE', (z - 1.0, 0, 1.55), s=0.45)
key_loc(pe, te0, (z - 1.05, 0, 1.6)); key_loc(pe, te1, (z - 0.75, 0, 1.45))
key_rot(pe, te0, (D(5), 0, D(-35))); key_rot(pe, te1, (D(8), 0, D(-20)))
tt_ = te0 + 0.3; k = 0
while tt_ < te1 - 0.2:
    puff(pe, nze[k % 4], tt_, size=0.35); k += 1; tt_ += 0.7
for i in range(12):
    u = (i + 1) / 12.0
    b_ = sphere(f'bp{i}', 0.05, glowB, (z - 0.9 + u * 3.0, u * 6.0, 1.75 + u * 0.55))
    visible(b_, te0 + 0.2 + i * 0.05)
for i in range(14):
    u = (i + 1) / 14.0
    r_ = sphere(f'rp{i}', 0.06, glowR, (z - 0.9 + u * 2.9, u * 5.0, 1.45 - 1.4 * u * u))
    visible(r_, tti - 0.6 + i * 0.12)
x445 = text3d('x445', 'x4.45', red, (z + 0.5, -0.5, 2.75), size=0.62, extrude=0.2, bevel=0.03)
visible(x445, tfour); pop(x445, tfour, 1.0, dur=0.28)
C('error', te0, d=6.6, cz=2.6, tz=2.75, dx=0.2, tx=0.4); focus(te0, 6.6)
C('error', te1 - 0.05, d=6.0, cz=2.4, tz=2.6, dx=0.4, tx=0.5); focus(te1, 5.8)
jolt(cam, tfour, amp=0.12)

# ---------------------------------------------- 5. crash: giant Mars, blue 200 KM ring, red 57 KM ring, the probe dives and burns up
z = ZONE['crash']
tc0 = T('crash'); tc1 = END('crash')
t200 = T('crash', word='two'); t57 = T('crash', word='fifty-seven') if any(w['text'].lower().startswith('fifty') for w in SC['crash']['words']) else T('crash', mark='j') + 0.9
tdes = T('crash', word='destroyed')
MC = (z, 7, -5.2)
mars = sphere('marsC', 6.0, marsM, MC, seg=96)
key_rot(mars, tc0, (0, 0, 0)); key_rot(mars, tc1, (0, 0, D(-12)))
sphere('marsCa', 6.25, atmoM, MC, seg=96)
ringB = torus('ring200', 7.4, 0.035, glowB, MC, rot=(R90, 0, 0))
visible(ringB, t200 - 0.1); pop(ringB, t200 - 0.1, 1.0, dur=0.4, overshoot=1.04)
ringR = torus('ring57', 6.55, 0.045, glowR, MC, rot=(R90, 0, 0))
visible(ringR, t57 - 0.1); pop(ringR, t57 - 0.1, 1.0, dur=0.4, overshoot=1.04)
k200 = text3d('k200', '200 KM', blue, (z - 1.9, 1.2, 2.55), size=0.42, extrude=0.08, bevel=0.015)
visible(k200, t200); pop(k200, t200, 1.0)
k57 = text3d('k57', '57 KM', red, (z + 1.8, 1.2, 1.8), size=0.5, extrude=0.12, bevel=0.02)
visible(k57, t57); pop(k57, t57, 1.0)
pc, nzc = probe('pC', (z - 3.0, 2.0, 3.4), s=0.5, body=goldC)
key_loc(pc, tc0, (z - 3.0, 2.5, 2.9)); key_loc(pc, t57 - 0.2, (z - 0.9, 2.6, 2.1))
key_loc(pc, tdes + 0.4, (z + 0.2, 2.8, 1.55))
key_rot(pc, tc0, (D(20), 0, D(-30))); key_rot(pc, tdes + 0.4, (D(70), D(40), D(20)))
key_emit(goldC, tc0, 0.0); key_emit(goldC, tdes - 0.6, 0.0); key_emit(goldC, tdes + 0.2, 3.0)
fb = sphere('fireball', 0.5, fireM, (z + 0.2, 2.8, 1.55))
visible(fb, tdes + 0.35, tdes + 1.2)
key_scale(fb, tdes + 0.35, 0.1); key_scale(fb, tdes + 0.65, 1.3); key_scale(fb, tdes + 1.15, 0.2)
visible(pc, tc0 - 0.1, tdes + 0.55)
C('crash', tc0, d=8.5, cz=3.2, tz=1.25, dx=-0.4, tx=-0.4); focus(tc0, 10.0)
C('crash', t57, d=7.6, cz=2.9, tz=1.15, dx=0.0, tx=0.0)
C('crash', tc1 - 0.05, d=7.2, cz=2.8, tz=1.15, dx=0.2, tx=0.1); focus(tc1, 9.5)
jolt(cam, t57, amp=0.1); jolt(cam, tdes + 0.35, amp=0.18)

# ---------------------------------------------- 6. ending: sky-blue set, yellow ruler spinning, YES / NO buttons pop in
z = ZONE['ending']
backdrop('bE', z)
rbox('eFloor', (40, 30, 0.1), matx('uFl', '#EAF4FB', rough=0.6), (z, -5, -0.05), bevel=0.0)
ru = empty('ruler', (z, 0, 2.6))
rbox('ru_b', (3.2, 0.12, 0.55), yellow, (0, 0, 0), bevel=0.04, parent=ru)
for i in range(17):
    h = 0.22 if i % 4 == 0 else 0.12
    rbox(f'ru_t{i}', (0.025, 0.14, h), darkm, (-1.5 + i * 3.0 / 16, -0.01, 0.275 - h / 2), bevel=0.003, parent=ru)
text3d('ru_cm', 'cm', darkm, (-1.2, -0.08, -0.12), size=0.18, extrude=0.02, bevel=0.003, parent=ru)
text3d('ru_in', 'in', darkm, (1.2, -0.08, -0.12), size=0.18, extrude=0.02, bevel=0.003, parent=ru)
key_rot(ru, T('ending'), (0, D(-8), 0)); key_rot(ru, END('ending'), (0, D(8), D(25)))
pen, _ = probe('pEnd', (z + 1.6, 1.0, 1.05), s=0.28)
key_rot(pen, T('ending'), (0, 0, 0)); key_rot(pen, END('ending'), (D(10), 0, D(120)))
tm = T('ending', mark='m')
for i, (txt, xx, m) in enumerate((('YES', -0.85, blue), ('NO', 0.85, red))):
    e = empty(f'btn{i}', (z + xx, -0.3, 1.35))
    rbox(f'btn{i}_p', (1.4, 0.4, 0.75), white, (0, 0, 0), bevel=0.3, parent=e)
    text3d(f'btn{i}_x', txt, m, (0, -0.23, -0.02), size=0.42, extrude=0.08, bevel=0.015, parent=e)
    visible(e, tm); pop(e, tm + i * 0.12, 1.0, dur=0.3)
    tw_ = T('ending', word='yes' if i == 0 else 'no')
    key_scale(e, tw_, 1.0); key_scale(e, tw_ + 0.12, (1.15, 1.15, 0.9)); key_scale(e, tw_ + 0.3, 1.0)
C('ending', T('ending'), d=6.4, cz=2.2, tz=2.0, dx=0.0, tx=0.0); focus(T('ending'), 6.4)
C('ending', END('ending'), d=6.0, cz=2.1, tz=2.0, dx=0.2, tx=0.1)
jolt(cam, T('ending') + 0.05, amp=0.08); jolt(cam, tm, amp=0.07)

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
