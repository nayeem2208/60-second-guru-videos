"""Blender build: Fake revenge. The story behind potato chips (30 Dec 2026).
Fun-first, no host, NO TEXT in 3D. Characters are objects: a googly-eyed potato, a fussy top hat with a
moustache and monocle (the diner), a googly-eyed chef's hat (the chef). Sets: kitchen table, a lake house at
dusk with mirror water, a fryer, sky-blue twist sets (pedestal, globe with a steamship), an old cookbook desk,
and an ending table with a heaped bowl of instanced chips. Look pass: procedural models + textures, emissive
lamps/oil/windows, Cycles light, haze cards, planar reflection (lake + glossy table), instancing (chips, trees,
dust), motion blur; bloom + grade in make_clips.py."""
import sys, json, math, os, random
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
random.seed(11)


def T(scene, word=None, nth=0, rel=None):
    s = SC[scene]
    if rel is not None:
        return s['start'] + rel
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
sc_.cycles.transparent_max_bounces = 12
sc_.render.use_persistent_data = True
sc_.render.use_motion_blur = True
sc_.render.motion_blur_shutter = 0.5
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
    sky.sun_elevation = D(6)
    sky.sun_rotation = D(200)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.3
except Exception as e:
    print('sky fallback', e)
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 3.0; sund.angle = D(3); sund.color = hexrgb('#FFCF9A')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (D(58), 0, D(25))
filld = bpy.data.lights.new('fill', 'SUN'); filld.energy = 0.9; filld.color = hexrgb('#A9CCFF')[:3]
fill = _link(bpy.data.objects.new('fill', filld)); fill.rotation_euler = (D(45), 0, D(-140))


def matx(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    return mat(name, color, rough=rough, metal=metal, coat=coat, emit=emit)


def noise_mat(name, c0, c1, scale=40, rough=0.8, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    if bump:
        b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        g.links.new(n.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def wood_mat(name, c0, c1, scale=4, rough=0.35, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    w = g.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 7
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(w.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.2
    g.links.new(w.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough
    try:
        p.inputs['Coat Weight'].default_value = coat
    except Exception:
        pass
    return m


def checker_mat(name, c0, c1, scale=8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    c = g.nodes.new('ShaderNodeTexChecker'); c.inputs['Scale'].default_value = scale
    c.inputs['Color1'].default_value = hexrgb(c0); c.inputs['Color2'].default_value = hexrgb(c1)
    g.links.new(c.outputs['Color'], p.inputs['Base Color'])
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.15
    g.links.new(n.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.75
    return m


# materials
potatoM = noise_mat('potato', '#B07A3C', '#D9A866', scale=6, rough=0.65, bump=0.35)
fleshM = noise_mat('flesh', '#F2D98C', '#FBE9B0', scale=20, rough=0.5)
friedM = noise_mat('fried', '#C06A00', '#EFA21A', scale=14, rough=0.3, bump=0.2)
chipM = noise_mat('chipM', '#B85E00', '#F2A900', scale=9, rough=0.25, bump=0.3)
white = matx('whiteP', '#F4F6F8', rough=0.3, coat=0.6)
black = matx('blackP', '#111317', rough=0.25, coat=0.8)
hatM = matx('hatM', '#17181C', rough=0.35, coat=0.6)
redM = matx('redP', '#B5121B', rough=0.25, coat=1.0)
gold = matx('gold', '#E0B04A', rough=0.2, metal=1.0)
steel = matx('steel', '#C9D1DA', rough=0.15, metal=1.0)
potM = matx('potM', '#2A2E35', rough=0.3, metal=0.7)
oilM = matx('oil', '#FF9A1F', rough=0.1, emit=4.0)
boardM = wood_mat('board', '#9A6A3B', '#C99560', scale=5)
floorM = wood_mat('floor', '#5E3B22', '#8E5F3A', scale=3, rough=0.3, coat=0.5)
tableM = checker_mat('cloth', '#C62828', '#F7F1E6', scale=10)
wallM = noise_mat('wall', '#A9D8F5', '#CFEAFB', scale=3, rough=0.9)
glowW = matx('glowW', '#FFE6A8', emit=3.0)
glowY = matx('glowY', '#FFD54F', emit=3.5)
glowR = matx('glowR', '#FF3B5C', emit=3.0)
skyWall = matx('skyWall', '#3FA9F5', rough=0.9, emit=0.35)
floorL = matx('floorL', '#EAF4FB', rough=0.05, metal=0.2)   # mirror-gloss floor (planar reflection)
lakeM = matx('lake', '#16324A', rough=0.03, metal=0.6)       # mirror water (planar reflection)
roofM = matx('roof', '#8E2B22', rough=0.5)
houseM = noise_mat('house', '#EDE7DA', '#FFFFFF', scale=12, rough=0.7)
leatherM = noise_mat('leather', '#5A2E17', '#8A4A26', scale=18, rough=0.55, bump=0.4)
pageM = noise_mat('page', '#E9DDBF', '#F6EEDB', scale=30, rough=0.8)
globeM = noise_mat('globe', '#2E8B57', '#1E6FB8', scale=2.2, rough=0.35)
grassM = noise_mat('grass', '#355E2A', '#6E9A45', scale=20)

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


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=10)
    o = bpy.context.active_object
    o.name = name; o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def cone(name, r1, r2, depth, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=24):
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


def googly(name, parent, loc, s=1.0):
    e = empty(name, loc, parent=parent)
    sphere(f'{name}_w', 0.2 * s, white, (0, 0, 0), parent=e, seg=24)
    pu = empty(f'{name}_pe', (0, -0.14 * s, 0), parent=e)
    sphere(f'{name}_p', 0.09 * s, black, (0, 0, 0), parent=pu, seg=16)
    return pu


def look(pupils, t, dx=0.0, dz=0.0, s=1.0):
    for p in pupils:
        key_loc(p, t, (dx * s, -0.14 * s, dz * s))


def dart(pupils, t0, t1, every=0.6, s=1.0):
    k = 0; t = t0
    while t < t1:
        look(pupils, t, (0.06 if k % 2 else -0.06), 0.02 * (k % 3 - 1), s); t += every; k += 1


def potato(name, loc, s=1.0):
    root = empty(name, loc)
    body = sphere(f'{name}_b', 0.62 * s, potatoM, (0, 0, 0.42 * s), scale=(1.0, 0.82, 0.74), parent=root)
    for i in range(6):  # potato "eyes" (little dimples)
        a = i * 1.1
        sphere(f'{name}_d{i}', 0.04 * s, matx(f'{name}_dm{i}', '#6E4A22', rough=0.8), (0.48 * s * math.cos(a), 0.36 * s * math.sin(a), 0.5 * s + 0.08 * s * math.sin(i)), parent=root, seg=8)
    pl = googly(f'{name}_eL', root, (-0.2 * s, -0.44 * s, 0.62 * s), s)
    pr = googly(f'{name}_eR', root, (0.2 * s, -0.44 * s, 0.62 * s), s)
    return root, (pl, pr)


def tophat(name, loc, s=1.0):
    """The fussy diner: a top hat with googly eyes, monocle and moustache (no person)."""
    root = empty(name, loc)
    cyl(f'{name}_brim', 0.62 * s, 0.06 * s, hatM, (0, 0, 0.03 * s), parent=root, seg=40)
    cyl(f'{name}_crown', 0.4 * s, 0.9 * s, hatM, (0, 0, 0.5 * s), parent=root, seg=40)
    cyl(f'{name}_band', 0.41 * s, 0.14 * s, redM, (0, 0, 0.14 * s), parent=root, seg=40)
    pl = googly(f'{name}_eL', root, (-0.15 * s, -0.36 * s, 0.6 * s), s * 0.9)
    pr = googly(f'{name}_eR', root, (0.15 * s, -0.36 * s, 0.6 * s), s * 0.9)
    torus(f'{name}_mono', 0.2 * s, 0.025 * s, gold, (0.15 * s, -0.52 * s, 0.6 * s), rot=(R90, 0, 0), parent=root)
    for sx in (-1, 1):
        capsule(f'{name}_mu{sx}', 0.06 * s, 0.32 * s, black, (sx * 0.02 * s, -0.4 * s, 0.34 * s), rot=(0, D(90 * sx + 10 * sx), 0), parent=root)
    return root, (pl, pr)


def chefhat(name, loc, s=1.0):
    root = empty(name, loc)
    cyl(f'{name}_band', 0.42 * s, 0.4 * s, white, (0, 0, 0.2 * s), parent=root, seg=32)
    for i, (x, y, z, r) in enumerate(((0, 0, 0.6, 0.38), (-0.25, 0, 0.55, 0.3), (0.25, 0, 0.55, 0.3), (0, 0.18, 0.62, 0.3))):
        sphere(f'{name}_puff{i}', r * s, white, (x * s, y * s, z * s), parent=root, seg=24)
    pl = googly(f'{name}_eL', root, (-0.14 * s, -0.4 * s, 0.24 * s), s * 0.85)
    pr = googly(f'{name}_eR', root, (0.14 * s, -0.4 * s, 0.24 * s), s * 0.85)
    return root, (pl, pr)


def knife(name, loc, s=1.0):
    root = empty(name, loc)
    rbox(f'{name}_bl', (0.42 * s, 0.06 * s, 1.0 * s), steel, (0, 0, -0.45 * s), bevel=0.02, parent=root)
    rbox(f'{name}_h', (0.14 * s, 0.1 * s, 0.38 * s), boardM, (0, 0, 0.19 * s), bevel=0.03, parent=root)
    return root


# chip source mesh (procedural: a wavy disc), instanced everywhere
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.22)
CHIP = bpy.context.active_object; CHIP.name = 'CHIP_SRC'
for v in CHIP.data.vertices:
    v.co.z = v.co.z * 0.08 + 0.03 * math.sin(v.co.x * 14) * math.cos(v.co.y * 11)
CHIP.data.materials.append(chipM)
for p_ in CHIP.data.polygons:
    p_.use_smooth = True
CHIP.location = (-999, -999, -50)


def inst(src, name, loc, rot=(0, 0, 0), s=1.0, parent=None):
    o = _link(bpy.data.objects.new(name, src.data)); o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s)
    if parent:
        o.parent = parent
    return o


def chip_pile(name, loc, n=90, R=0.6, h=0.5, parent=None):
    root = empty(name, loc, parent=parent)
    for i in range(n):
        a = random.uniform(0, 6.28); r = R * math.sqrt(random.random())
        z = h * (1 - (r / R) ** 2) * random.random()
        inst(CHIP, f'{name}_c{i}', (r * math.cos(a), r * math.sin(a), z), (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 6.28)), random.uniform(0.8, 1.2), parent=root)
    return root


def bowl(name, loc, s=1.0):
    root = empty(name, loc)
    cyl(f'{name}_b', 0.75 * s, 0.32 * s, white, (0, 0, 0.16 * s), parent=root, seg=40)
    torus(f'{name}_rim', 0.75 * s, 0.05 * s, white, (0, 0, 0.32 * s), parent=root)
    pile = chip_pile(f'{name}_pile', (0, 0, 0.3 * s), n=110, R=0.7 * s, h=0.45 * s, parent=root)
    return root, pile


def plate(name, loc, s=1.0):
    root = empty(name, loc)
    cyl(f'{name}_p', 0.7 * s, 0.05 * s, white, (0, 0, 0.025 * s), parent=root, seg=40)
    torus(f'{name}_r', 0.66 * s, 0.035 * s, white, (0, 0, 0.06 * s), parent=root)
    return root


def thick_fries(name, parent, n=9):
    out = []
    for i in range(n):
        f_ = rbox(f'{name}_{i}', (0.16, 0.16, 0.85), friedM, ((i % 3 - 1) * 0.2 + random.uniform(-0.04, 0.04), (i // 3 - 1) * 0.18, 0.12 + 0.06 * (i % 2)),
                  rot=(R90 + random.uniform(-0.2, 0.2), random.uniform(-0.3, 0.3), random.uniform(-0.4, 0.4)), bevel=0.025, parent=parent)
        out.append(f_)
    return out


def room(tag, x, back_col=None):
    """Warm room: glossy wood floor, back wall with a glowing window, table with a checked cloth."""
    rbox(f'{tag}_floor', (30, 30, 0.1), floorM, (x, 2, -0.05), bevel=0.0)
    rbox(f'{tag}_wall', (30, 0.2, 12), back_col or wallM, (x, 6, 5), bevel=0.0)
    rbox(f'{tag}_win', (2.4, 0.1, 2.2), glowW, (x + 2.8, 5.85, 3.2), bevel=0.05)
    for k in (-1, 0, 1):
        rbox(f'{tag}_winbar{k}', (0.08, 0.12, 2.3), boardM, (x + 2.8 + k * 0.8, 5.8, 3.2), bevel=0.01)
    rbox(f'{tag}_table', (5.5, 3.2, 0.12), tableM, (x, 0.6, 0.94), bevel=0.04)
    rbox(f'{tag}_tside', (5.5, 0.04, 0.5), tableM, (x, -1.0, 0.68), bevel=0.02)
    for sx in (-1, 1):  # lamp glows on the wall
        sphere(f'{tag}_lamp{sx}', 0.22, glowY, (x + sx * 4.2 - 1.4, 5.8, 4.4), seg=16)


def skyset(tag, x):
    rbox(f'{tag}_back', (40, 0.2, 30), skyWall, (x, 5, 3), bevel=0.0)
    rbox(f'{tag}_floor', (40, 30, 0.1), floorL, (x, -5, 0.0), bevel=0.0)


def spray(tag, t, origin, n=8, parent=None):
    for i in range(n):
        c = inst(CHIP, f'{tag}_sp{i}', origin, s=1.0, parent=parent)
        a = i * 6.28 / n + 0.3
        dx, dy = 1.3 * math.cos(a), 0.6 * math.sin(a) - 0.3
        visible(c, t)
        key_loc(c, t, origin)
        key_loc(c, t + 0.3, (origin[0] + dx * 0.6, origin[1] + dy * 0.6, origin[2] + 1.4 + 0.3 * (i % 3)))
        key_loc(c, t + 0.7, (origin[0] + dx, origin[1] + dy, origin[2] - 0.05))
        key_rot(c, t, (0, 0, 0)); key_rot(c, t + 0.7, (random.uniform(3, 9), random.uniform(2, 6), 0))


def hearts(tag, t, origin, n=4):
    for i in range(n):
        h = empty(f'{tag}_h{i}', origin)
        for sx in (-1, 1):
            sphere(f'{tag}_h{i}_{sx}', 0.1, glowR, (sx * 0.08, 0, 0.05), parent=h, seg=12)
        cone(f'{tag}_h{i}_c', 0.17, 0.0, 0.2, glowR, (0, 0, -0.08), rot=(D(180), 0, 0), parent=h, seg=12)
        visible(h, t + i * 0.15)
        key_loc(h, t + i * 0.15, origin)
        key_loc(h, t + i * 0.15 + 1.2, (origin[0] + (i - 1.5) * 0.4, origin[1], origin[2] + 1.3))
        pop(h, t + i * 0.15, 1.0)


ORDER = ['hook', 'legend', 'twist', 'older', 'ending']
ZONE = {k: i * 150 for i, k in enumerate(ORDER)}

# ---------------------------------------------- 1. hook: googly potato on a board, a giant knife SLAMS down, chips spray, top hat glares
z = ZONE['hook']
room('rH', z)
rbox('hBoard', (2.4, 1.6, 0.12), boardM, (z, 0.2, 1.06), bevel=0.05)
pt, pup = potato('potH', (z - 0.15, 0.1, 1.12), 1.0)
th, thp = tophat('hatH', (z + 1.2, 1.5, 1.0), 0.85)
pl_ = plate('plH', (z - 1.45, 1.3, 1.0), 0.8); thick_fries('frH', pl_, 6)
kn = knife('knH', (z + 0.75, 0.15, 3.6), 1.2)
key_loc(kn, 0.0, (z + 0.75, 0.15, 3.6)); key_loc(kn, 0.18, (z + 0.75, 0.15, 2.22)); key_loc(kn, 0.9, (z + 0.75, 0.15, 2.22))
key_rot(kn, 0.0, (0, D(-25), 0)); key_rot(kn, 0.18, (0, 0, 0)); key_rot(kn, 0.24, (0, D(4), 0)); key_rot(kn, 0.32, (0, D(-3), 0)); key_rot(kn, 0.4, (0, 0, 0))
key_loc(kn, 1.4, (z + 0.75, 0.15, 3.2))
for k_, tt in enumerate((1.6, 2.0, 2.4, 2.8)):  # keeps chopping happily
    key_loc(kn, tt, (z + 0.75, 0.15, 2.22)); key_loc(kn, tt + 0.2, (z + 0.75, 0.15, 2.9))
key_loc(pt, 0.18, (z - 0.15, 0.1, 1.12)); key_loc(pt, 0.4, (z - 0.35, 0.1, 1.75)); key_loc(pt, 0.62, (z - 0.4, 0.1, 1.12))
squash(pt, 0.62, 1.0)
spray('spH', 0.2, (z + 0.75, 0.2, 1.2), n=9)
look(pup, 0, 0.06, 0.02); look(pup, 0.2, 0.08, 0.05); look(pup, 0.7, -0.07, 0.0); dart(pup, 1.2, 4.6, 0.5)
tl = T('hook', 'lied')
look(pup, tl - 0.05, 0.0, 0.0); look(pup, tl + 0.08, 0.08, 0.06); look(pup, tl + 0.5, -0.08, 0.06)
key_rot(pt, tl - 0.05, (0, 0, 0)); key_rot(pt, tl + 0.12, (0, 0, D(-22))); key_rot(pt, tl + 0.3, (0, 0, D(8))); key_rot(pt, tl + 0.45, (0, 0, 0))
for k_ in range(int(END('hook') / 0.3) + 1):
    key_rot(th, k_ * 0.3, (D(4 if k_ % 2 else -4), 0, D(-15)))
dart(thp, 0, END('hook'), 0.8, 0.9)
cam_key(cam, 0, (z + 0.5, -3.6, 2.15), (z + 0.1, 0.4, 1.95)); focus(0, 3.7)
cam_key(cam, END('hook') - 0.05, (z + 0.3, -3.0, 2.05), (z + 0.05, 0.4, 1.95)); focus(END('hook'), 3.1)
jolt(cam, 0.18, amp=0.13); jolt(cam, tl, amp=0.07)

# ---------------------------------------------- 2. legend: lake house at dusk -> table (fries sent back) -> kitchen (slice, fry) -> table (bowl, hearts, oops)
z = ZONE['legend']
tL0 = T('legend'); tSar = T('legend', 'saratoga'); tA = T('legend', 'a'); tfr = T('legend', 'fries'); tthick = T('legend', 'thick')
tSo = T('legend', 'so'); tsl = T('legend', 'slices'); tfry = T('legend', 'fries', 1); ttake = T('legend', 'take'); tlove = T('legend', 'loves'); toops = T('legend', 'oops')
# A) lake house (x = z)
bpy.ops.mesh.primitive_plane_add(size=1)
lake = bpy.context.active_object; lake.name = 'lake'; lake.scale = (120, 40, 1); lake.location = (z, -6, 0.0); lake.data.materials.append(lakeM)
rbox('shore', (120, 40, 0.4), grassM, (z, 34, 0.0), bevel=0.0)
hx, hy = z, 16
hs = empty('house', (hx, hy, 0.2))
rbox('h_body', (9, 4.5, 3.6), houseM, (0, 0, 1.8), bevel=0.1, parent=hs)
for sx in (-1, 1):
    rbox(f'h_roof{sx}', (9.6, 2.9, 0.25), roofM, (0, sx * 1.15, 4.25), rot=(D(-32 * sx), 0, 0), bevel=0.05, parent=hs)
rbox('h_porch', (9.6, 1.6, 0.15), boardM, (0, -3.0, 0.3), bevel=0.04, parent=hs)
for i in range(6):
    cyl(f'h_post{i}', 0.08, 2.4, white, (-4.4 + i * 1.76, -3.7, 1.5), parent=hs, seg=12)
rbox('h_porchroof', (9.8, 1.8, 0.15), roofM, (0, -3.0, 2.75), bevel=0.04, parent=hs)
wins = []
for i in range(5):
    for j in range(2):
        w_ = rbox(f'h_win{i}{j}', (0.8, 0.1, 0.9), glowW, (-3.4 + i * 1.7, -2.27, 1.1 + j * 1.5), bevel=0.04, parent=hs)
        wins.append(w_)
        visible(w_, tSar + 0.08 * (i + j * 5))
cyl('h_chim', 0.3, 1.6, roofM, (2.8, 0.8, 4.8), parent=hs, seg=16)
pop(hs, tL0 - 0.02, 1.0, dur=0.35, overshoot=1.08)
cam_key(cam, tL0, (hx - 3.0, hy - 32, 2.6), (hx - 0.5, hy, 3.6)); focus(tL0, 32)
cam_key(cam, tA - 0.1, (hx + 0.5, hy - 28, 2.4), (hx, hy, 3.5))
# B/D) table set (x = z + 40)
zb = z + 40
room('rL', zb)
plB = plate('plB', (zb - 0.3, 0.2, 1.0), 1.0); fr = thick_fries('frB', plB, 9)
thB, thBp = tophat('hatB', (zb + 0.25, 1.7, 1.0), 1.0)
key_loc(plB, tfr - 0.1, (zb - 0.3, 1.0, 1.0)); key_loc(plB, tfr + 0.35, (zb - 0.3, -0.2, 1.0))  # pushed back toward camera
for k_ in range(6):  # "too thick!" head shake
    key_rot(thB, tthick - 0.1 + k_ * 0.09, (0, 0, D(18 if k_ % 2 else -18)))
key_rot(thB, tthick + 0.5, (0, 0, 0))
squash(thB, tthick - 0.1, 1.0)
for f_ in fr:
    key_loc(f_, tthick + 0.05, f_.location[:]); key_loc(f_, tthick + 0.2, (f_.location[0], f_.location[1], f_.location[2] + 0.35)); key_loc(f_, tthick + 0.4, f_.location[:])
look(thBp, tA - 0.1, -0.06, 0.04); look(thBp, tfr, 0.0, -0.08); look(thBp, tthick, 0.07, 0.0)
cam_key(cam, tA - 0.05, (zb + 0.9, -3.2, 2.3), (zb, 0.8, 1.95)); focus(tA - 0.05, 3.6)
cam_key(cam, tSo - 0.1, (zb + 0.4, -2.8, 2.2), (zb - 0.1, 0.8, 1.9))
# C) kitchen: board + knife + chef hat, then the fryer (x = z + 80)
zc = z + 80
room('rK', zc)
rbox('kBoard', (2.4, 1.6, 0.12), boardM, (zc - 0.6, 0.2, 1.06), bevel=0.05)
ptK, pupK = potato('potK', (zc - 1.0, 0.2, 1.12), 0.9)
chK, chKp = chefhat('chefK', (zc + 0.7, 1.7, 1.3), 1.1)
knK = knife('knK', (zc - 0.25, 0.2, 2.9), 1.1)
t = tsl - 0.15; k_ = 0
while t < tfry - 0.3:
    key_loc(knK, t, (zc - 0.25 - 0.03 * k_, 0.2, 2.85)); key_loc(knK, t + 0.1, (zc - 0.25 - 0.03 * k_, 0.2, 2.15)); t += 0.2; k_ += 1
slices = []
for i in range(9):  # thin slices appear as it chops
    s_ = cyl(f'slice{i}', 0.3, 0.025, fleshM, (zc - 0.1 + i * 0.04, 0.2 - 0.02 * i, 1.14 + 0.025 * i), rot=(0, D(70), 0), seg=24)
    visible(s_, tsl + i * 0.2); pop(s_, tsl + i * 0.2, 1.0, dur=0.2)
    slices.append(s_)
key_scale(ptK, tsl - 0.1, (1, 1, 1)); key_scale(ptK, tfry - 0.3, (0.55, 0.8, 0.8))
look(pupK, tsl, 0.06, 0.06); look(pupK, tsl + 0.6, -0.06, 0.06)
for k_ in range(int((tfry - tSo) / 0.35) + 1):
    key_loc(chK, tSo + k_ * 0.35, (zc + 0.7, 1.7, 1.3 + (0.12 if k_ % 2 else 0)))
dart(chKp, tSo, tfry, 0.5, 0.85)
cam_key(cam, tSo - 0.05, (zc + 0.2, -3.0, 2.3), (zc - 0.2, 0.6, 1.95)); focus(tSo - 0.05, 3.4)
cam_key(cam, tfry - 0.3, (zc - 0.1, -2.6, 2.2), (zc - 0.4, 0.6, 1.9))
# the fryer, close (x = z + 120)
zf = z + 120
room('rF', zf)
cyl('pot', 1.0, 0.8, potM, (zf, 0.6, 1.4), seg=40)
torus('potRim', 1.0, 0.06, potM, (zf, 0.6, 1.8))
cyl('oilS', 0.94, 0.05, oilM, (zf, 0.6, 1.72), seg=40)
for i in range(18):
    b_ = sphere(f'bub{i}', 0.05 + 0.03 * (i % 3), matx(f'bubm{i}', '#FFE08A', rough=0.1, emit=1.5), (zf + random.uniform(-0.7, 0.7), 0.6 + random.uniform(-0.6, 0.6), 1.74), seg=10)
    t0 = tfry - 0.2 + (i % 6) * 0.12
    for kk in range(4):
        key_scale(b_, t0 + kk * 0.45, (0.2, 0.2, 0.2)); key_scale(b_, t0 + kk * 0.45 + 0.22, (1.2, 1.2, 1.2))
for i in range(7):
    s_ = cyl(f'fslice{i}', 0.3, 0.025, fleshM, (zf - 0.6 + i * 0.2, 0.5, 3.6), rot=(D(20 * i), D(40), 0), seg=24)
    td = tfry - 0.25 + i * 0.1
    key_loc(s_, tfry - 0.3, (zf - 0.6 + i * 0.2, 0.5, 3.6)); key_loc(s_, td + 0.35, (zf - 0.5 + i * 0.17, 0.6 + 0.1 * (i % 2), 1.76))
    key_rot(s_, td + 0.35, (R90, 0, i)); key_rot(s_, ttake, (R90 + 0.2, 0.1, i + 1))
cam_key(cam, tfry - 0.25, (zf + 0.4, -2.6, 3.0), (zf, 0.6, 2.05)); focus(tfry - 0.25, 3.2)
cam_key(cam, ttake - 0.2, (zf + 0.2, -2.2, 2.9), (zf, 0.6, 2.0))
# D) back at the table: a bowl of chips SLAMS down; the hat loves them (hearts); chips vanish; the chef hat peeks in: oops
bwD, pileD = bowl('bowlD', (zb - 0.35, 0.0, 1.0), 1.0)
visible(bwD, ttake - 0.1)
key_loc(bwD, ttake - 0.1, (zb - 0.35, 0.0, 2.6)); key_loc(bwD, ttake + 0.12, (zb - 0.35, 0.0, 1.0))
squash(bwD, ttake + 0.12, 1.0)
visible(plB, tL0, ttake - 0.1)
key_loc(thB, tlove - 0.05, (zb + 0.25, 1.7, 1.0)); key_loc(thB, tlove + 0.2, (zb + 0.25, 1.7, 1.6)); key_loc(thB, tlove + 0.45, (zb + 0.25, 1.7, 1.0))
squash(thB, tlove + 0.45, 1.0)
hearts('hD', tlove, (zb + 0.25, 1.4, 2.2))
pile_kids = list(pileD.children)
for i, c in enumerate(pile_kids[::-1][:60]):
    visible(c, ttake - 0.1, tlove + 0.25 + i * 0.015)
chD, chDp = chefhat('chefD', (zb - 2.6, 1.2, 1.0), 0.9)
visible(chD, toops - 0.4)
key_loc(chD, toops - 0.4, (zb - 3.6, 1.2, 1.0)); key_loc(chD, toops, (zb - 2.2, 1.2, 1.0))
key_rot(chD, toops, (0, D(-14), 0)); key_rot(chD, toops + 0.3, (0, D(-6), 0))
look(chDp, toops, 0.08, 0.05)
look(thBp, ttake, 0.0, -0.08); look(thBp, tlove, 0.0, 0.06)
cam_key(cam, ttake - 0.1, (zb - 0.7, -3.0, 2.35), (zb - 0.2, 0.7, 1.95)); focus(ttake - 0.1, 3.4)
cam_key(cam, END('legend') - 0.05, (zb - 0.9, -3.3, 2.4), (zb - 0.5, 0.7, 1.95))
jolt(cam, tSar, amp=0.05); jolt(cam, tthick, amp=0.1); jolt(cam, ttake + 0.12, amp=0.13); jolt(cam, toops, amp=0.06)

# ---------------------------------------------- 3. twist: sky-blue pedestal (top hat in the spotlight) -> globe with a steamship to Europe -> chef hat shakes "no"
z = ZONE['twist']
skyset('sT', z)
tc = T('twist', "here's"); tv = T('twist', 'vanderbilt'); teu = T('twist', 'that', 1); tcrum = T('twist', 'and')
cyl('ped', 0.9, 1.2, white, (z, 0.5, 0.6), seg=40)
torus('pedRing', 0.9, 0.04, glowY, (z, 0.5, 1.2))
thT, thTp = tophat('hatT', (z, 0.5, 1.22), 1.1)
for k_ in range(int((teu - tc) / 0.25) + 2):
    key_rot(thT, tc + k_ * 0.25, (0, 0, D(-20 + 10 * k_)))
pop(thT, tv, 1.0, dur=0.3, overshoot=1.25, from_s=0.8)
dart(thTp, tc, teu, 0.5)
spot = bpy.data.lights.new('spotT', 'SPOT'); spot.energy = 900; spot.spot_size = D(35); spot.color = hexrgb('#FFF2CC')[:3]
so = _link(bpy.data.objects.new('spotT', spot)); so.location = (z, -1.0, 6.5); so.rotation_euler = (D(12), 0, 0)
for i in range(8):  # sparkles around the hat on "Vanderbilt"
    a = i * 6.28 / 8
    sp_ = sphere(f'spk{i}', 0.06, glowY, (z + 1.0 * math.cos(a), 0.3, 2.0 + 0.7 * math.sin(a)), seg=10)
    visible(sp_, tv, tv + 0.9); pop(sp_, tv + i * 0.03, 1.0)
cam_key(cam, tc - 0.05, (z + 0.6, -3.8, 2.4), (z, 0.5, 2.0)); focus(tc, 4.2)
cam_key(cam, teu - 0.15, (z + 0.2, -3.2, 2.3), (z, 0.5, 2.0))
# globe (x = z + 40)
zg = z + 40
skyset('sG', zg)
gl = empty('globe', (zg, 0.5, 2.0))
sphere('gl_s', 1.15, globeM, (0, 0, 0), parent=gl, seg=48)
torus('gl_ring', 1.32, 0.03, gold, (0, 0, 0), rot=(D(23), 0, 0), parent=gl)
cyl('gl_stand', 0.08, 0.9, gold, (zg, 0.5, 0.45), seg=12)
cyl('gl_base', 0.5, 0.1, gold, (zg, 0.5, 0.05), seg=24)
key_rot(gl, teu - 0.1, (D(23), 0, D(-40))); key_rot(gl, tcrum + 0.1, (D(23), 0, D(40)))
orb = empty('shipOrbit', (zg, 0.5, 2.0))
ship = empty('ship', (0, -1.22, 0.25), parent=orb)
rbox('sh_hull', (0.55, 0.18, 0.14), redM, (0, 0, 0), bevel=0.05, parent=ship)
rbox('sh_deck', (0.36, 0.15, 0.1), white, (0, 0, 0.11), bevel=0.03, parent=ship)
cyl('sh_fun', 0.04, 0.16, black, (0.05, 0, 0.22), parent=ship, seg=10)
thS, thSp = tophat('hatS', (-0.12, 0, 0.17), 0.22); thS.parent = ship; thS.location = (-0.12, 0, 0.17)
key_rot(orb, teu - 0.1, (0, D(-40), 0)); key_rot(orb, tcrum + 0.1, (0, D(30), 0))
for k_ in range(8):
    key_rot(ship, teu + k_ * 0.18, (D(6 if k_ % 2 else -6), 0, 0))
cam_key(cam, teu - 0.1, (zg + 0.3, -3.6, 2.35), (zg, 0.5, 2.05)); focus(teu, 3.6)
cam_key(cam, tcrum - 0.12, (zg + 0.1, -3.2, 2.3), (zg, 0.5, 2.05))
# chef hat shaking "no" (x = z + 80)
zh_ = z + 80
skyset('sC', zh_)
chT, chTp = chefhat('chefT', (zh_, 0.5, 1.0), 1.4)
cyl('chPed', 0.9, 1.0, white, (zh_, 0.5, 0.5), seg=40)
for k_ in range(12):
    key_rot(chT, tcrum + 0.3 + k_ * 0.11, (0, 0, D(22 if k_ % 2 else -22)))
key_rot(chT, tcrum + 0.3 + 12 * 0.11 + 0.1, (0, 0, 0))
squash(chT, tcrum + 0.05, 1.0)
look(chTp, tcrum, 0.0, 0.06); dart(chTp, tcrum + 0.3, END('twist'), 0.3, 1.2)
cam_key(cam, tcrum - 0.05, (zh_ + 0.4, -3.8, 2.5), (zh_, 0.5, 2.05)); focus(tcrum, 4.1)
cam_key(cam, END('twist') - 0.05, (zh_ + 0.1, -3.3, 2.4), (zh_, 0.5, 2.05))
jolt(cam, tc + 0.05, amp=0.1); jolt(cam, tv, amp=0.06); jolt(cam, tcrum + 0.05, amp=0.08)

# ---------------------------------------------- 4. older: a dusty old cookbook bursts open, potato slices float out into a pan; the chef hat faints
z = ZONE['older']
room('rO', z, back_col=noise_mat('wallO', '#3F5F7A', '#5A7C98', scale=3, rough=0.9))
tw = T('older', 'worse'); tbk = T('older', 'cookbook'); tfy = T('older', 'frying'); t1817 = T('older', '1817'); tdec = T('older', 'decades')
bk = empty('book', (z - 1.15, 0.3, 1.02)); bk.scale = (1.5, 1.5, 1.5)
rbox('bk_back', (1.3, 1.7, 0.08), leatherM, (0.65, 0, 0.04), bevel=0.03, parent=bk)
rbox('bk_pagesR', (1.2, 1.6, 0.18), pageM, (0.62, 0, 0.17), bevel=0.02, parent=bk)
hingeL = empty('bk_hinge', (0, 0, 0.0), parent=bk)
rbox('bk_front', (1.3, 1.7, 0.08), leatherM, (0.65, 0, 0.3), bevel=0.03, parent=hingeL)
rbox('bk_pagesL', (1.2, 1.6, 0.06), pageM, (0.62, 0, 0.22), bevel=0.02, parent=hingeL)
rbox('bk_spine', (0.12, 1.7, 0.36), leatherM, (0, 0, 0.18), bevel=0.04, parent=bk)
key_rot(hingeL, tw, (0, 0, 0)); key_rot(hingeL, tbk, (0, 0, 0)); key_rot(hingeL, tbk + 0.35, (0, D(-185), 0)); key_rot(hingeL, tbk + 0.5, (0, D(-175), 0)); key_rot(hingeL, tbk + 0.6, (0, D(-180), 0))
key_rot(hingeL, tdec, (0, D(-180), 0)); key_rot(hingeL, tdec + 0.2, (0, 0, 0))  # slams shut
squash(bk, tdec + 0.2, 1.0)
glowPage = rbox('bk_glow', (1.65, 2.25, 0.01), glowW, (z - 0.2, 0.3, 1.45), bevel=0.0)
visible(glowPage, tbk + 0.3, tdec + 0.15)
pan = empty('pan', (z + 1.05, 0.9, 1.0))
cyl('pan_b', 0.6, 0.12, potM, (0, 0, 0.06), parent=pan, seg=32)
rbox('pan_h', (0.9, 0.12, 0.06), boardM, (0.95, 0, 0.1), bevel=0.03, parent=pan)
cyl('pan_oil', 0.55, 0.02, oilM, (0, 0, 0.13), parent=pan, seg=32)
for i in range(6):
    s_ = cyl(f'oslice{i}', 0.2, 0.02, fleshM, (z - 0.2, 0.3, 1.5), rot=(0, 0, 0), seg=20)
    td = tbk + 0.35 + i * 0.18
    visible(s_, td)
    key_loc(s_, td, (z - 0.2, 0.3, 1.5)); key_loc(s_, td + 0.5, (z + 0.2 + 0.12 * i, 0.4, 2.3 + 0.12 * (i % 2)))
    key_loc(s_, tfy + 0.4 + i * 0.12, (z + 0.9 + 0.1 * (i % 3), 0.8 + 0.1 * (i % 2), 1.15))
    key_rot(s_, td, (0, 0, 0)); key_rot(s_, td + 0.5, (D(60), D(40 * i), 0)); key_rot(s_, tfy + 0.4 + i * 0.12, (0, 0, i))
# dust motes: one tiny emissive mesh, instanced
dsrc = sphere('DUST', 0.02, matx('dustM', '#FFF3C4', emit=3.0), (-999, -999, -50), seg=6)
for i in range(70):
    d_ = inst(dsrc, f'dust{i}', (z - 0.4 + random.uniform(-1.4, 1.8), 0.3 + random.uniform(-1, 1), 1.3 + random.uniform(0, 1.6)))
    key_loc(d_, tw, d_.location[:]); key_loc(d_, END('older'), (d_.location[0] + random.uniform(-0.3, 0.3), d_.location[1], d_.location[2] + 0.5))
chO, chOp = chefhat('chefO', (z + 1.9, 2.0, 1.0), 0.8)
key_rot(chO, tdec + 0.1, (0, 0, 0)); key_rot(chO, tdec + 0.55, (0, D(80), 0))  # faints
key_loc(chO, tdec + 0.1, (z + 1.9, 2.0, 1.0)); key_loc(chO, tdec + 0.55, (z + 2.05, 2.0, 1.35))
look(chOp, tbk, 0.07, 0.04); look(chOp, tdec, 0.0, 0.08)
cam_key(cam, tw - 0.05, (z + 0.2, -3.4, 2.9), (z + 0.1, 0.8, 1.85)); focus(tw, 3.9)
cam_key(cam, END('older') - 0.05, (z + 0.1, -3.0, 2.8), (z + 0.05, 0.8, 1.85))
jolt(cam, tbk + 0.35, amp=0.08); jolt(cam, tdec + 0.2, amp=0.12)

# ---------------------------------------------- 5. ending: heaped bowl of chips, happy potato, top hat + chef hat bouncing, chips hop
z = ZONE['ending']
room('rE', z)
bwE, pileE = bowl('bowlE', (z, 0.5, 1.0), 1.15)
ptE, pupE = potato('potE', (z - 1.25, 0.0, 1.0), 0.75)
thE, thEp = tophat('hatE', (z + 1.25, 1.6, 1.0), 0.75)
chE, chEp = chefhat('chefE', (z - 0.3, 2.2, 1.0), 0.75)
tn0 = T('ending'); tfk = T('ending', 'fake'); tq = T('ending', 'did')
for o, ph in ((thE, 0.0), (chE, 0.2), (ptE, 0.1)):
    for k_ in range(int((END('ending') - tn0) / 0.4) + 1):
        key_loc(o, tn0 + ph + k_ * 0.4, (o.location[0], o.location[1], 1.0 + (0.15 if k_ % 2 else 0)))
for p_ in (pupE, thEp, chEp):
    dart(p_, tn0, END('ending'), 0.7, 0.8)
key_rot(thE, tfk, (0, 0, 0)); key_rot(thE, tfk + 0.15, (0, D(-25), 0)); key_rot(thE, tfk + 0.4, (0, 0, 0))  # bonks
kids = list(pileE.children)
for i, c in enumerate(kids[:12]):
    tt = tq + 0.1 * i
    l0 = c.location[:]
    key_loc(c, tt, l0); key_loc(c, tt + 0.2, (l0[0], l0[1], l0[2] + 0.5)); key_loc(c, tt + 0.4, l0)
cam_key(cam, tn0, (z + 0.8, -3.6, 2.5), (z, 0.6, 1.95)); focus(tn0, 3.9)
cam_key(cam, END('ending'), (z - 0.6, -3.4, 2.45), (z, 0.6, 1.95))
jolt(cam, tfk, amp=0.08)

# ================================================================ LOOK PASS extras
# procedural trees (joined mesh) instanced along the lake shore + haze cards for depth fog
def joined(name, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    return o
leaf = noise_mat('leafN', '#2F6B2A', '#6FA544', scale=8, rough=0.6)
barkM = matx('bark', '#5A3B26', rough=0.8)
TREE = joined('TREE', [cyl('_tt', 0.18, 1.6, barkM, (0, 0, 0.8), seg=10), cone('_tf1', 1.3, 0.0, 2.4, leaf, (0, 0, 2.6), seg=10),
                       cone('_tf2', 1.0, 0.0, 2.0, leaf, (0, 0, 3.6), seg=10)])
TREE.location = (-999, -999, -50)
zl = ZONE['legend']
for i in range(60):
    x = zl + random.uniform(-40, 40)
    if abs(x - zl) < 6:
        continue
    o = inst(TREE, f'tree{i}', (x, random.uniform(17, 34), 0.2), (0, 0, random.uniform(0, 6.28)), random.uniform(1.0, 1.9))
hazeM = matx('haze', '#F3DCC0', rough=1.0, emit=0.6)
_hg = hazeM.node_tree; _hp = _hg.nodes['Principled BSDF']
_htc = _hg.nodes.new('ShaderNodeTexCoord'); _hsep = _hg.nodes.new('ShaderNodeSeparateXYZ')
_hg.links.new(_htc.outputs['Generated'], _hsep.inputs['Vector'])
_hmr = _hg.nodes.new('ShaderNodeMapRange'); _hmr.inputs['From Min'].default_value = 0.5; _hmr.inputs['From Max'].default_value = 0.85
_hmr.inputs['To Min'].default_value = 0.2; _hmr.inputs['To Max'].default_value = 0.0
_hg.links.new(_hsep.outputs['Y'], _hmr.inputs['Value']); _hg.links.new(_hmr.outputs['Result'], _hp.inputs['Alpha'])
for k, dy in enumerate((24, 30, 40, 55)):
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object; o.name = f'hz{k}'
    o.scale = (160, 40, 1); o.rotation_euler = (R90, 0, 0); o.location = (zl, dy, -14)
    o.data.materials.append(hazeM)

for o in (cam,):
    if o.animation_data and o.animation_data.action:
        try:
            fcs = o.animation_data.action.fcurves
        except Exception:
            fcs = [fc for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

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
