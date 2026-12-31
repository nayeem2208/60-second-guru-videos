"""Blender build: How was the Eiffel Tower built in two years? (made 31 Dec 2026 for Fri 1 Jan 2027, 8:00 am IST).
First video in the owner's "How was it built?" cinematic story format (31 Dec): Paris 1887 at golden hour, iron lattice,
workers for scale, a tabletop model, close-ups of hands and tools, the camera always moving (eased + handheld).
Motion v2 rules: every frame at 24 fps, eased Bezier keys, anticipation / arcs / overshoot / squash, idle life on every
worker (breathing, blinking, head turns), staggered timing. NO TEXT in the 3D: every word is in scenes.js.
Scale: the tower is 1:10 (30 m tall here = 300 m); workers on the site are scaled 0.1, close-up sets are 1:1."""
import sys, json, math, os, random
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy, bmesh
from mathutils import Vector
from lib3d import *  # noqa
from lib3d import _finish, _link
import lib_anim as A

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']
R = math.radians
RES = tuple(int(x) for x in os.environ.get('RES', '540x960').split('x'))
sc = reset(DUR, res=RES, samples=int(os.environ.get('SAMPLES', 8)))
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1
sc.cycles.transparent_max_bounces = 10
sc.render.use_persistent_data = True
sc.render.use_motion_blur = os.environ.get('MBLUR', '1') == '1'; sc.render.motion_blur_shutter = 0.5
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
except Exception as e:
    print('view fallback', e)
random.seed(11)
O = bpy.data.objects


def T(scene, word=None, nth=0):
    s = SC[scene]
    if word is None:
        return s['start']
    hits = [w for w in s['words'] if w['text'].lower().strip('.,?!:\'') == word.lower()]
    return s['start'] + hits[nth]['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


# ================================================================ world: golden-hour Paris sky, warm sun, cool fill
world = sc.world; nt = world.node_tree; bg = nt.nodes['Background']
try:
    sky = nt.nodes.new('ShaderNodeTexSky')
    for st in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try:
            sky.sky_type = st; break
        except Exception:
            pass
    sky.sun_elevation = R(11); sky.sun_rotation = R(215)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.22
except Exception as e:
    print('sky fallback', e); bg.inputs['Color'].default_value = hexrgb('#F2C79B'); bg.inputs['Strength'].default_value = 0.7
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 3.0; sund.angle = R(2.0); sund.color = hexrgb('#FFDCB8')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (R(76), 0, R(35))
fd = bpy.data.lights.new('fill', 'SUN'); fd.energy = 0.55; fd.color = hexrgb('#9DBEFF')[:3]
fill = _link(bpy.data.objects.new('fill', fd)); fill.rotation_euler = (R(40), 0, R(-150))


# ================================================================ materials (procedural texture on everything)
def nmat(name, c0, c1, scale=6.0, rough=0.6, metal=0.0, bump=0.15, detail=6, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    try:
        p.inputs['Coat Weight'].default_value = coat
    except KeyError:
        pass
    if bump:
        n2 = g.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 10
        b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        g.links.new(n2.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
        mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.7; mr.inputs['To Max'].default_value = min(1, rough * 1.4)
        g.links.new(n2.outputs['Fac'], mr.inputs['Value']); g.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


def wood(name, c0, c1, scale=5.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    w = g.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 9
    w.inputs['Detail'].default_value = 4
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(w.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.3
    g.links.new(w.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.7
    return m


def brick_windows(name, wall, win, scale=4.0):
    """Haussmann-style facade: a brick texture whose 'bricks' are dark windows and whose mortar is cream stone."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    tc = g.nodes.new('ShaderNodeTexCoord')
    bt = g.nodes.new('ShaderNodeTexBrick'); bt.offset = 0.0
    bt.inputs['Scale'].default_value = scale; bt.inputs['Mortar Size'].default_value = 0.32
    bt.inputs['Brick Width'].default_value = 0.6; bt.inputs['Row Height'].default_value = 0.5
    bt.inputs['Color1'].default_value = hexrgb(win); bt.inputs['Color2'].default_value = hexrgb(win)
    bt.inputs['Mortar'].default_value = hexrgb(wall)
    g.links.new(tc.outputs['Object'], bt.inputs['Vector'])
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3
    mix = g.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = 0.12
    g.links.new(bt.outputs['Color'], mix.inputs[6]); g.links.new(n.outputs['Color'], mix.inputs[7])
    g.links.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.8
    return m


IRON = nmat('iron', '#33241D', '#5A4031', scale=14, rough=0.5, metal=0.35, bump=0.12)     # painted puddled iron, worn
IRON2 = nmat('iron2', '#2A1E18', '#45342A', scale=10, rough=0.55, metal=0.3, bump=0.1)
STEEL = nmat('steel', '#6F7378', '#A3A8AE', scale=30, rough=0.3, metal=0.9, bump=0.06)
DIRT = nmat('dirt', '#5E5242', '#857560', scale=3, rough=0.9, bump=0.35)
STONE = nmat('stone', '#BFAE92', '#DCCDB2', scale=5, rough=0.85, bump=0.4)
TIMBER = wood('timber', '#6E4A2A', '#A9774A', 6)
TIMBER2 = wood('timber2', '#5A3A20', '#8C6038', 9)
TABLEW = wood('tablew', '#4E2E18', '#86552F', 3)
ZINC = nmat('zinc', '#55667A', '#7D8FA3', scale=12, rough=0.4, metal=0.5, bump=0.08)
FACADE = brick_windows('facade', '#E3D3B5', '#3A3A44', 3.0)
CHIM = nmat('chim', '#9A5A40', '#C07A58', scale=8, rough=0.8)
WATER = nmat('water', '#1E3B44', '#2C5560', scale=2, rough=0.04, metal=0.3, bump=0.05, coat=1.0)
LEAF = nmat('leaf', '#355E25', '#6E8F35', scale=8, rough=0.7, bump=0.2)
BARK = mat('bark', '#4A3222', rough=0.85)
SAND = nmat('sand', '#C9A46A', '#E3C58E', scale=40, rough=0.95, bump=0.5)
PAPER = nmat('paper', '#E9DFC8', '#F6EEDC', scale=6, rough=0.85, bump=0.05)
BLUEP = brick_windows('blueprint', '#E8F0FF', '#1F4FA8', 12.0)
BRASS = nmat('brass', '#9C7A2E', '#D8B456', scale=20, rough=0.25, metal=0.95, bump=0.04)
GLOWO = mat('glowO', '#FF7A12', emit=4.0)
GLOWHOT = mat('glowHot', '#FF4A10', emit=6.0)
GLOWW = mat('glowW', '#FFF1D6', emit=3.0)
GHOST = mat('ghost', '#FF8A1F', emit=2.5)
SKIN = nmat('skin', '#C98E68', '#DDA27C', scale=5, rough=0.55, bump=0.02)
HAIR = mat('hair', '#2A1D16', rough=0.5)
WHITE = mat('white', '#F2EEE6', rough=0.5)
BLACK = mat('black', '#0E0E12', rough=0.3, coat=0.6)
JACK_BLUE = nmat('jblue', '#1D3E8E', '#2A55B8', scale=9, rough=0.75, bump=0.25)   # royal-blue work jackets (brand)
JACK_BROWN = nmat('jbrown', '#5A3F2A', '#7A5A3E', scale=9, rough=0.8, bump=0.25)
JACK_GREY = nmat('jgrey', '#4E5560', '#6E7680', scale=9, rough=0.8, bump=0.25)
TROUS = nmat('trous', '#2E2A26', '#47413B', scale=9, rough=0.85, bump=0.25)
TROUS2 = nmat('trous2', '#6E6250', '#8F8068', scale=9, rough=0.85, bump=0.25)
CAPM = nmat('capm', '#2A2A30', '#3E3E48', scale=12, rough=0.8, bump=0.2)
APRON = nmat('apron', '#6B4A32', '#8C6646', scale=7, rough=0.9, bump=0.3)
COAL = nmat('coal', '#121010', '#2A2522', scale=20, rough=0.9, bump=0.4)
HORSE = nmat('horse', '#5A3420', '#7A4A2C', scale=6, rough=0.7, bump=0.15)

# shared unit beam (instancing: every lattice member is one object sharing this mesh)
_bm = bmesh.new(); bmesh.ops.create_cube(_bm, size=1.0)
for v in _bm.verts:
    v.co.z += 0.5
BEAMME = bpy.data.meshes.new('BEAM'); _bm.to_mesh(BEAMME); _bm.free(); BEAMME.materials.append(IRON)
_bm = bmesh.new(); bmesh.ops.create_cube(_bm, size=1.0)
for v in _bm.verts:
    v.co.z += 0.5
BEAMW = bpy.data.meshes.new('BEAMW'); _bm.to_mesh(BEAMW); _bm.free(); BEAMW.materials.append(TIMBER)


def beam(name, p, q, t=0.06, me=None, parent=None, tw=None):
    p = Vector(p); q = Vector(q); d = q - p
    o = _link(bpy.data.objects.new(name, me or BEAMME))
    o.location = p; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.scale = (t, tw or t, max(d.length, 1e-3))
    if parent:
        o.parent = parent
    return o


def cone(name, r1, r2, d, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=24):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=d, vertices=seg)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return _finish(o, m)


def torus(name, Rr, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=40):
    bpy.ops.mesh.primitive_torus_add(major_radius=Rr, minor_radius=r, major_segments=seg, minor_segments=10)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return _finish(o, m)


def limb(name, a, b, r, m, parent=None):
    a = Vector(a); b = Vector(b); d = b - a
    o = capsule(name, r, d.length, m, (0, 0, 0), parent=parent)
    o.location = a; o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    return o


def joined(name, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        if o.data.users > 1:
            o.data = o.data.copy()
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return o


def inst(src, name, loc, rz=0.0, s=1.0, parent=None):
    o = _link(bpy.data.objects.new(name, src.data)); o.location = loc; o.rotation_euler = (0, 0, rz)
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    if parent: o.parent = parent
    return o


def hide_keys(o, states):
    """states: list of (frame, hidden) changes, applied to the object (no children)."""
    for fr, h in states:
        o.hide_render = h; o.keyframe_insert('hide_render', frame=fr)
        o.hide_viewport = h; o.keyframe_insert('hide_viewport', frame=fr)


cam = camera(lens=30)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
cam.data.clip_start = 0.02; cam.data.clip_end = 900
C = A.Cam(cam)
CUTS = []
_pose0 = C.pose
def _pose(t, l, tg, cut=False):
    if cut:
        CUTS.append(t)
    _pose0(t, l, tg, cut=cut)
C.pose = _pose


def focus(t, d, fstop=None):
    cam.data.dof.focus_distance = d; cam.data.dof.keyframe_insert('focus_distance', frame=A.F(t))
    if fstop:
        cam.data.dof.aperture_fstop = fstop; cam.data.dof.keyframe_insert('aperture_fstop', frame=A.F(t))


def lens(t, mm):
    cam.data.lens = mm; cam.data.keyframe_insert('lens', frame=A.F(t))


# ================================================================ the worker (rigged, stylized, 1880s)
def worker(name, loc, jacket=JACK_BLUE, trous=TROUS, s=1.0, cap=True, apron=False, heading=0.0, mustache=True):
    """Standing worker ~1.8 m. Pivots: root, torso (hips), head, eyes, brows, mouth, sh_L/sh_R, el_L/el_R, hip_L/hip_R.
    Arms hang along -Z: side raise = shoulder Y (left +, right -), forward = negative X; elbow bend = negative X."""
    root = empty(name, loc); root.scale = (s, s, s); root.rotation_euler = (0, 0, heading)
    rig = {'root': root}
    for side, sx in (('L', -1), ('R', 1)):
        hp = empty(f'{name}_hip{side}', (sx * 0.12, 0, 0.95), parent=root)
        limb(f'{name}_thigh{side}', (0, 0, 0), (0, 0, -0.46), 0.085, trous, parent=hp)
        limb(f'{name}_shin{side}', (0, 0, -0.46), (0, 0.0, -0.84), 0.075, trous, parent=hp)
        rbox(f'{name}_boot{side}', (0.14, 0.27, 0.12), BLACK, (0, -0.05, -0.88), bevel=0.05, parent=hp)
        rig[f'hip_{side}'] = hp
    torso = empty(f'{name}_torso', (0, 0, 0.95), parent=root); rig['torso'] = torso
    sphere(f'{name}_body', 0.3, jacket, (0, 0, 0.3), scale=(1.0, 0.72, 1.25), parent=torso, seg=32)
    sphere(f'{name}_pelvis', 0.22, trous, (0, 0, 0.02), scale=(1.15, 0.85, 0.6), parent=torso, seg=20)
    torus(f'{name}_belt', 0.235, 0.025, BLACK, (0, 0, 0.1), rot=(0, 0, 0), parent=torso, seg=28)
    rbox(f'{name}_collar', (0.26, 0.08, 0.06), WHITE, (0, -0.16, 0.62), bevel=0.02, parent=torso)
    for k in range(3):
        sphere(f'{name}_btn{k}', 0.018, BRASS, (0, -0.215, 0.48 - 0.12 * k), parent=torso, seg=8)
    if apron:
        rbox(f'{name}_apron', (0.4, 0.03, 0.75), APRON, (0, -0.24, 0.05), bevel=0.02, parent=torso)
    head = empty(f'{name}_head', (0, 0, 0.66), parent=torso); rig['head'] = head
    cyl(f'{name}_neck', 0.07, 0.14, SKIN, (0, 0, 0.04), parent=head, seg=16)
    sphere(f'{name}_skull', 0.17, SKIN, (0, -0.01, 0.24), scale=(0.95, 0.98, 1.1), parent=head, seg=32)
    sphere(f'{name}_nose', 0.035, SKIN, (0, -0.175, 0.23), scale=(0.8, 1.0, 1.1), parent=head, seg=12)
    for sx in (-1, 1):
        sphere(f'{name}_ear{sx}', 0.04, SKIN, (sx * 0.165, 0, 0.23), scale=(0.5, 0.8, 1.1), parent=head, seg=10)
    if mustache:
        for sx in (-1, 1):
            sphere(f'{name}_mus{sx}', 0.05, HAIR, (sx * 0.045, -0.16, 0.185), scale=(1.2, 0.45, 0.45), parent=head, seg=12)
    eyes = empty(f'{name}_eyes', (0, -0.15, 0.27), parent=head); rig['eyes'] = eyes
    brows = empty(f'{name}_brows', (0, -0.155, 0.325), parent=head); rig['brows'] = brows
    for sx in (-1, 1):
        sphere(f'{name}_ew{sx}', 0.032, WHITE, (sx * 0.06, 0, 0), scale=(1, 0.5, 1.15), parent=eyes, seg=12)
        sphere(f'{name}_ep{sx}', 0.019, BLACK, (sx * 0.062, -0.013, 0), scale=(1, 0.5, 1.15), parent=eyes, seg=10)
        rbox(f'{name}_brow{sx}', (0.06, 0.02, 0.016), HAIR, (sx * 0.06, 0, 0), rot=(0, R(-10 * sx), 0), bevel=0.006, parent=brows)
    mouth = empty(f'{name}_mouth', (0, -0.15, 0.135), parent=head); rig['mouth'] = mouth
    sphere(f'{name}_mouthM', 0.035, mat('mouthm', '#4A1A1A', 0.5), (0, 0, 0), scale=(1.2, 0.4, 0.6), parent=mouth, seg=12)
    if cap:
        cyl(f'{name}_cap', 0.175, 0.07, CAPM, (0, 0.0, 0.37), parent=head, seg=24)
        rbox(f'{name}_brim', (0.26, 0.13, 0.02), CAPM, (0, -0.15, 0.345), rot=(R(8), 0, 0), bevel=0.01, parent=head)
    else:
        sphere(f'{name}_hair', 0.17, HAIR, (0, 0.02, 0.3), scale=(1.0, 1.0, 0.7), parent=head, seg=20)
    for side, sx in (('L', -1), ('R', 1)):
        sh = empty(f'{name}_sh{side}', (sx * 0.29, 0, 0.55), parent=torso)
        limb(f'{name}_ua{side}', (0, 0, 0), (0, 0, -0.3), 0.075, jacket, parent=sh)
        el = empty(f'{name}_el{side}', (0, 0, -0.3), parent=sh)
        limb(f'{name}_fa{side}', (0, 0, 0), (0, 0, -0.27), 0.065, jacket, parent=el)
        sphere(f'{name}_hand{side}', 0.058, SKIN, (0, 0, -0.33), scale=(0.85, 0.75, 1.0), parent=el, seg=14)
        hand = empty(f'{name}_grip{side}', (0, -0.02, -0.34), parent=el)
        rig[f'sh_{side}'] = sh; rig[f'el_{side}'] = el; rig[f'grip_{side}'] = hand
    return rig


def pose(rig, t, **kw):
    for k, v in kw.items():
        A.rot(rig[k], t, (R(v[0]), R(v[1]), R(v[2])))


REST = dict(sh_L=(0, 8, 0), el_L=(-12, 0, 0), sh_R=(0, -8, 0), el_R=(-12, 0, 0), torso=(0, 0, 0), head=(0, 0, 0))


def life(rig, t0, t1, look=None):
    """Idle life: breathing, blinks, small head turns and weight shifts. look: list of (t, (x, z)) head angles."""
    A.breathe(rig['torso'], t0, t1, period=random.uniform(1.4, 1.9), amt=0.018)
    A.blink(rig['eyes'], t0, t1, every=random.uniform(2.0, 2.8))
    for tt, (hx, hz) in (look or []):
        A.rot(rig['head'], tt, (R(hx), 0, R(hz)))


# ================================================================ the tower (1:10), procedural lattice
H2 = 11.5   # second floor; the four legs merge above it


def Wd(z):
    return 0.3 + 5.95 * math.exp(-z / 9.2)


def LW(z):
    return max(1.15, 2.5 - 0.118 * z)


def corners(z, sx, sy):
    if z <= H2:
        w = Wd(z); a = w - LW(z)
        return [Vector((sx * a, sy * a, z)), Vector((sx * w, sy * a, z)), Vector((sx * w, sy * w, z)), Vector((sx * a, sy * w, z))]
    w = Wd(z)
    return [Vector((-w, -w, z)), Vector((w, -w, z)), Vector((w, w, z)), Vector((-w, w, z))]


TOWER_PARTS = []   # (object, z_appear)


def lattice_between(tag, ca, cb, t_ch, t_br, z, root, s):
    for i in range(4):
        TOWER_PARTS.append((beam(f'{tag}c{i}', ca[i] * s, cb[i] * s, t_ch * s, parent=root), z, tag))
        j = (i + 1) % 4
        TOWER_PARTS.append((beam(f'{tag}h{i}', cb[i] * s, cb[j] * s, t_br * s, parent=root), z, tag))
        TOWER_PARTS.append((beam(f'{tag}d{i}', ca[i] * s, cb[j] * s, t_br * 0.7 * s, parent=root), z, tag))
        TOWER_PARTS.append((beam(f'{tag}e{i}', ca[j] * s, cb[i] * s, t_br * 0.7 * s, parent=root), z, tag))


def tower(tag, origin, s=1.0, dz_leg=0.62, dz_top=0.95, parts=None):
    """Returns (root, parts list of (obj, z)). Members are instances of one beam mesh."""
    global TOWER_PARTS
    TOWER_PARTS = []
    root = empty(tag, origin)
    zs = [0.0]
    while zs[-1] < H2 - 1e-6:
        zs.append(min(H2, zs[-1] + dz_leg))
    for li, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        for k in range(len(zs) - 1):
            lattice_between(f'{tag}L{li}_{k}_', corners(zs[k], sx, sy), corners(zs[k + 1], sx, sy), 0.11, 0.05, zs[k], root, s)
    zt = [H2]
    while zt[-1] < 27.6 - 1e-6:
        zt.append(min(27.6, zt[-1] + dz_top))
    for k in range(len(zt) - 1):
        lattice_between(f'{tag}U{k}_', corners(zt[k], 1, 1), corners(zt[k + 1], 1, 1), 0.09, 0.04, zt[k], root, s)
    # platforms: deep perimeter girders + deck + railing posts
    for zp, hgt in ((5.7, 0.45), (H2, 0.3), (27.6, 0.18)):
        w = Wd(zp) + (0.25 if zp < 20 else 0.15)
        for i, (p, q) in enumerate((((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w)))):
            g = beam(f'{tag}pg{zp}_{i}', Vector((p[0], p[1], zp - hgt)) * s, Vector((q[0], q[1], zp - hgt)) * s, 0.16 * s, parent=root, tw=hgt * s)
            g.scale = (0.16 * s, hgt * s * 2, g.scale[2])
            TOWER_PARTS.append((g, zp - 0.01, f'{tag}pg'))
            TOWER_PARTS.append((beam(f'{tag}pr{zp}_{i}', Vector((p[0], p[1], zp + 0.12)) * s, Vector((q[0], q[1], zp + 0.12)) * s, 0.025 * s, parent=root), zp, f'{tag}pr'))
        d = rbox(f'{tag}deck{zp}', (2 * w * s, 2 * w * s, 0.06 * s), IRON2, (0, 0, (zp - 0.02) * s), bevel=0.01, parent=root)
        TOWER_PARTS.append((d, zp - 0.01, f'{tag}deck'))
    # arches between the legs under the first floor (the tower's signature curves)
    for side in range(4):
        rz = side * math.pi / 2
        pts = []
        for k in range(17):
            th = math.pi * k / 16
            x = (Wd(3.6) - LW(3.6)) * 1.15 * math.cos(th); z = 2.2 + 2.9 * math.sin(th)
            y = -(Wd(z) - LW(z) * 0.35)
            v = Vector((x, y, z)); v.rotate(__import__('mathutils').Euler((0, 0, rz)))
            pts.append(v)
        for k in range(16):
            TOWER_PARTS.append((beam(f'{tag}ar{side}_{k}', pts[k] * s, pts[k + 1] * s, 0.09 * s, parent=root), 5.0, f'{tag}ar'))
    # top: lantern and mast
    for o, z in ((cyl(f'{tag}lan', 0.35 * s, 0.9 * s, IRON, (0, 0, 28.1 * s), parent=root, seg=16), 27.6),
                 (sphere(f'{tag}dome', 0.33 * s, IRON, (0, 0, 28.6 * s), scale=(1, 1, 0.6), parent=root, seg=16), 27.6),
                 (cyl(f'{tag}mast', 0.05 * s, 1.6 * s, IRON, (0, 0, 29.4 * s), parent=root, seg=8), 27.6)):
        TOWER_PARTS.append((o, z, f'{tag}top'))
    return root, list(TOWER_PARTS)


def growth(parts, Hfun, t0, t1, step=2):
    """Key hide_render so a part shows while its z < H(t). Parts that appear during a growing stretch pop in (scale)."""
    f0, f1 = A.F(t0), A.F(t1)
    for o, z, _ in parts:
        states = []; prev = None
        base = tuple(o.scale)
        for fr in list(range(1, f1 + 1, step)) + [f1]:
            tt = (fr - 1) / 24.0
            vis = Hfun(tt) > z + 1e-4
            if vis != prev:
                states.append((fr, not vis))
                prev = vis
        hide_keys(o, states)


# ----------------------------------------------------------------------------- build heights over time (story order)
th0 = 0.0
tP = T('plan'); tC = T('catch'); tK = T('kit'); tRv = T('rivets'); tL = T('legs'); tRe = T('reveal'); tE = T('ending')
tkit = T('kit', 'kit'); tline = T('legs', 'line'); tcranes = T('legs', 'cranes'); tgrew = T('legs', 'grew')
tEiffel = T('reveal', 'eiffel')


def H(t):
    def lerp(a, b, u):
        u = max(0.0, min(1.0, u)); u = u * u * (3 - 2 * u)
        return a + (b - a) * u
    if t < tP:                     # hook: a flash-forward to the first floor being finished
        return lerp(5.75, 7.0, t / (tP - 0.2))
    if t < tC:                     # Paris 1887: only foundations
        return 0.0
    if t < tK:                     # the catch: four legs rising, leaning, not joined
        return lerp(0.3, 4.6, (t - tC) / (tK - tC - 0.6))
    if t < tL:                     # kit: the giant kit snaps on
        return lerp(4.6, 5.0, (t - tkit + 0.4) / 1.0)
    if t < tRe:                    # legs: scaffolds, sand boxes, jacks -> joined; then cranes climb with it
        if t < tcranes - 0.2:
            return lerp(5.0, 5.75, (t - tline + 0.2) / 0.6)
        return lerp(5.75, 13.5, (t - tcranes) / (tgrew + 0.5 - tcranes))
    return lerp(13.5, 31.0, (t - tRe) / 2.6)


Z0 = 0.0          # site zone
TWR, TPARTS = tower('tw', (Z0, 0, 0))
growth(TPARTS, H, 0, DUR)

# foundations (masonry) under each leg
for li, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    w = Wd(0); a = w - LW(0)
    rbox(f'fnd{li}', (LW(0) + 0.9, LW(0) + 0.9, 0.6), STONE, (sx * (a + w) / 2, sy * (a + w) / 2, 0.15), bevel=0.06)
    rbox(f'fndb{li}', (LW(0) + 1.6, LW(0) + 1.6, 0.25), STONE, (sx * (a + w) / 2, sy * (a + w) / 2, -0.05), bevel=0.04)

# ground, river (planar reflection), Paris around
gp = rbox('ground', (700, 700, 0.2), DIRT, (0, 60, -0.16), bevel=0.0)
rbox('river', (700, 16, 0.05), WATER, (0, -34, -0.02), bevel=0.0)
rbox('quayN', (700, 1.2, 0.6), STONE, (0, -25.6, 0.0), bevel=0.05)
rbox('quayS', (700, 1.2, 0.6), STONE, (0, -42.4, 0.0), bevel=0.05)

# one Haussmann building (facade + zinc mansard + chimneys), instanced ~170 times
bparts = [rbox('_bb', (4.0, 3.0, 4.2), FACADE, (0, 0, 2.1), bevel=0.04)]
bparts.append(cone('_br', 3.0, 2.0, 1.4, ZINC, (0, 0, 4.9), rot=(0, 0, R(45)), seg=4))
bparts[-1].scale = (1.0, 0.75, 1.0)
for k, (cx, cy) in enumerate(((-1.2, 0.6), (0.4, -0.5), (1.3, 0.7))):
    bparts.append(rbox(f'_bc{k}', (0.35, 0.3, 1.2), CHIM, (cx, cy, 5.6), bevel=0.02))
BLD = joined('BLD', bparts); BLD.location = (-999, -999, -60)
# a chestnut tree for the quays and the Champ de Mars
tparts = [cyl('_tt', 0.12, 1.4, BARK, (0, 0, 0.7), seg=8), sphere('_tc1', 0.9, LEAF, (0, 0, 1.9), scale=(1, 1, 0.85), seg=12),
          sphere('_tc2', 0.6, LEAF, (0.45, 0.2, 2.3), seg=10), sphere('_tc3', 0.55, LEAF, (-0.4, -0.2, 2.2), seg=10)]
TREE = joined('TREE', tparts); TREE.location = (-999, -999, -60)
bi = 0
for row in range(6):                                  # across the river (camera side) and behind the site
    for k in range(58):
        x = -120 + k * 4.2 + random.uniform(-0.2, 0.2)
        for y0, flip in ((-50 - row * 9, 0), (48 + row * 10, math.pi)):
            if abs(x) < 26 and y0 > 0 and row < 1:
                continue
            if row > 3 and random.random() < 0.5:
                continue
            inst(BLD, f'bld{bi}', (x, y0 + random.uniform(-0.6, 0.6), 0), flip + random.uniform(-0.03, 0.03),
                 (random.uniform(1.0, 1.08), random.uniform(0.95, 1.15), random.uniform(0.85, 1.3))); bi += 1
for side in (-1, 1):                                  # flanking blocks along the Champ de Mars
    for k in range(10):
        inst(BLD, f'bldS{side}{k}', (side * random.uniform(30, 40), -15 + k * 7, 0), R(90) * side, random.uniform(0.9, 1.25)); bi += 1
for k in range(60):
    inst(TREE, f'trq{k}', (-150 + k * 5 + random.uniform(-1, 1), -23.8 + random.uniform(-0.4, 0.4), 0), random.uniform(0, 6), random.uniform(0.8, 1.2))
    if not (-16 < -150 + k * 5 < 4):
        inst(TREE, f'trq2{k}', (-150 + k * 5 + random.uniform(-1, 1), -44.5 + random.uniform(-0.4, 0.4), 0), random.uniform(0, 6), random.uniform(0.8, 1.2))
for k in range(40):
    side = -1 if k % 2 else 1
    inst(TREE, f'trc{k}', (side * random.uniform(16, 24), random.uniform(-18, 40), 0), random.uniform(0, 6), random.uniform(0.7, 1.1))

# site clutter: stacked girder sections (instanced), timber stacks, sheds, tiny static workers
GIRD = joined('GIRD', [beam('_g1', (0, -0.2, 0), (0, -0.2, 1.4), 0.09), beam('_g2', (0, 0.2, 0), (0, 0.2, 1.4), 0.09),
                       beam('_g3', (0, -0.2, 0), (0, 0.2, 0.47), 0.04), beam('_g4', (0, 0.2, 0.47), (0, -0.2, 0.94), 0.04),
                       beam('_g5', (0, -0.2, 0.94), (0, 0.2, 1.4), 0.04)])
GIRD.location = (-999, -999, -60)
for k in range(34):
    x = random.choice((-1, 1)) * random.uniform(8, 15); y = random.uniform(-12, 12)
    for lay in range(random.randint(1, 3)):
        inst(GIRD, f'gs{k}_{lay}', (x + random.uniform(-0.05, 0.05), y, 0.1 + lay * 0.1), 0, 1.0).rotation_euler = (R(90), 0, random.uniform(0, 3.14))
SHED = joined('SHED', [rbox('_s1', (3.0, 2.0, 1.6), TIMBER2, (0, 0, 0.8), bevel=0.03),
                       cone('_s2', 2.2, 0.2, 0.8, ZINC, (0, 0, 2.0), rot=(0, 0, R(45)), seg=4)])
SHED.location = (-999, -999, -60)
for k, (x, y) in enumerate(((-13, 9), (12.5, 10), (-16, -6), (15, -8), (-10, 15))):
    inst(SHED, f'shed{k}', (x, y, 0), random.uniform(-0.3, 0.3), 0.9)

# tiny workers around the site for scale (one joined static figure, instanced)
_w = worker('_wk', (0, 0, 0), JACK_BLUE)
_wparts = [o for o in bpy.data.objects if o.name.startswith('_wk') and o.type == 'MESH']
for o in _wparts:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
WK = joined('WKS', _wparts); WK.location = (-999, -999, -60)
for o in [o for o in bpy.data.objects if o.name.startswith('_wk') and o.type == 'EMPTY']:
    bpy.data.objects.remove(o)
for k in range(26):
    a = random.uniform(0.15, 3.0); r = random.uniform(3.5, 11)
    inst(WK, f'tw{k}', (r * math.cos(a), r * math.sin(a), 0), random.uniform(0, 6.28), 0.1)

# wooden scaffold towers under the leaning legs (catch + legs scenes)
SCAF = []
for li, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    w = Wd(4.6); a = w - LW(4.6); cx, cy = sx * (a + 0.35), sy * (a + 0.35)
    root = empty(f'scaf{li}', (cx, cy, 0))
    for k in range(6):
        z0 = k * 0.75; z1 = z0 + 0.75
        for i, (dx, dy) in enumerate(((-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4))):
            j = ((-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4))[(i + 1) % 4]
            beam(f'scaf{li}_{k}_{i}v', (dx, dy, z0), (dx, dy, z1), 0.07, me=BEAMW, parent=root)
            beam(f'scaf{li}_{k}_{i}h', (dx, dy, z1), (j[0], j[1], z1), 0.05, me=BEAMW, parent=root)
            beam(f'scaf{li}_{k}_{i}d', (dx, dy, z0), (j[0], j[1], z1), 0.035, me=BEAMW, parent=root)
    rbox(f'scaf{li}_box', (0.7, 0.7, 0.3), TIMBER2, (0, 0, 4.6), bevel=0.02, parent=root)   # sand box on top
    SCAF.append(root)
    visible(root, tC + 1.2, tRe + 1.4)

# ghost platform outline: where the four legs must meet (catch)
gw = Wd(5.7) + 0.25
GH = empty('ghost', (0, 0, 5.7))
GHOSTME = BEAMME.copy(); GHOSTME.materials[0] = GHOST
for i, (p, q) in enumerate((((-gw, -gw), (gw, -gw)), ((gw, -gw), (gw, gw)), ((gw, gw), (-gw, gw)), ((-gw, gw), (-gw, -gw)))):
    beam(f'gh{i}', (p[0], p[1], 0), (q[0], q[1], 0), 0.05, me=GHOSTME, parent=GH)
visible(GH, T('catch', 'meet') - 0.1, T('catch', 'clock') - 0.1)
A.scl(GH, T('catch', 'meet') - 0.1, 0.6); A.scl(GH, T('catch', 'meet') + 0.3, 1.04); A.scl(GH, T('catch', 'meet') + 0.5, 1.0)


# ----------------------------------------------------------------------------- steam cranes that climb the legs
def crane(name, s=0.1):
    root = empty(name, (0, 0, 0)); root.scale = (s, s, s)
    rbox(f'{name}_base', (1.6, 1.6, 0.4), IRON2, (0, 0, 0.2), bevel=0.04, parent=root)
    cyl(f'{name}_boil', 0.35, 1.2, BLACK, (-0.4, 0.3, 1.0), parent=root, seg=16)
    cyl(f'{name}_stack', 0.09, 0.8, BLACK, (-0.4, 0.3, 2.0), parent=root, seg=10)
    turret = empty(f'{name}_tur', (0, 0, 0.4), parent=root)
    beam(f'{name}_mast', (0.3, 0, 0), (0.3, 0, 3.0), 0.16, parent=turret)
    jib = empty(f'{name}_jib', (0.3, 0, 2.6), parent=turret)
    beam(f'{name}_jb', (0, 0, 0), (3.6, 0, 1.3), 0.12, parent=jib)
    beam(f'{name}_tie', (0, 0, 0.6), (3.6, 0, 1.3), 0.03, parent=jib)
    hook = empty(f'{name}_hook', (3.6, 0, 1.3), parent=jib)
    beam(f'{name}_rope', (0, 0, 0), (0, 0, -2.2), 0.015, me=BEAMME, parent=hook)
    g = inst(GIRD, f'{name}_load', (0, 0, -2.4), 0, 1.2, parent=hook); g.rotation_euler = (R(90), 0, 0)
    return root, turret, hook


BEAMBLK = BEAMME.copy(); BEAMBLK.materials[0] = mat('craneblk', '#1A1A1E', rough=0.45, metal=0.4)
CRANES = []
for li, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    cr, tur, hk = crane(f'crane{li}', s=0.42)
    for o in cr.children_recursive:
        if o.type == 'MESH' and o.data == BEAMME:
            o.data = BEAMBLK
    CRANES.append((cr, tur, hk, sx, sy))


def crane_at(t):
    hh = max(0.3, H(t) - 0.15)
    zz = min(hh, 26.5)
    return zz


for li, (cr, tur, hk, sx, sy) in enumerate(CRANES):
    t = 0.0
    while t <= DUR + 0.5:
        z = crane_at(t)
        if z > H2:
            c = corners(z, 1, 1); w = Wd(z); p = Vector((sx * (w - 0.5), sy * (w - 0.5), z))
        else:
            c = corners(z, sx, sy); p = c[0] + Vector((-sx * 0.15, -sy * 0.15, 0))
        A.loc(cr, t, (p.x, p.y, p.z))
        t += 0.25
    A.rot(tur, 0, (0, 0, math.atan2(-sy, -sx) + R(30 * li)))
    tt = 0.0; k = 0
    while tt < DUR:                                     # jibs swing slowly, loads bob (background life)
        A.rot(tur, tt, (0, 0, math.atan2(-sy, -sx) + R(30 * li + (25 if k % 2 else -20))))
        A.loc(hk, tt, (3.6, 0, 1.3 + (0.25 if k % 2 else -0.1)))
        tt += 2.2 + 0.4 * li; k += 1
    for o in [cr] + list(cr.children_recursive):
        hide_keys(o, [(1, False), (A.F(tP), True), (A.F(tC + 2.0), False), (A.F(tK), True), (A.F(tL + 8.0), False), (A.F(tRe + 2.4), True)])


# ----------------------------------------------------------------------------- haze cards (layered height fog)
SKYM = bpy.data.materials.new('skymatte'); SKYM.use_nodes = True
_sg = SKYM.node_tree; _so = _sg.nodes['Material Output']; _sg.nodes.remove(_sg.nodes['Principled BSDF'])
_se = _sg.nodes.new('ShaderNodeEmission'); _stc = _sg.nodes.new('ShaderNodeTexCoord'); _ssep = _sg.nodes.new('ShaderNodeSeparateXYZ')
_sr = _sg.nodes.new('ShaderNodeValToRGB'); _sr.color_ramp.elements[0].color = hexrgb('#E9B98C'); _sr.color_ramp.elements[1].color = hexrgb('#7FA6D8')
_sr.color_ramp.elements[0].position = 0.25; _sr.color_ramp.elements[1].position = 0.85
_sg.links.new(_stc.outputs['Generated'], _ssep.inputs['Vector']); _sg.links.new(_ssep.outputs['Z'], _sr.inputs['Fac'])
_sg.links.new(_sr.outputs['Color'], _se.inputs['Color']); _se.inputs['Strength'].default_value = 0.9; _sg.links.new(_se.outputs[0], _so.inputs['Surface'])
hazeM = mat('haze', '#F6D3AE', rough=1.0, emit=0.55)
_hg = hazeM.node_tree; _hp = _hg.nodes['Principled BSDF']
_htc = _hg.nodes.new('ShaderNodeTexCoord'); _hsep = _hg.nodes.new('ShaderNodeSeparateXYZ')
_hg.links.new(_htc.outputs['Generated'], _hsep.inputs['Vector'])
_hmr = _hg.nodes.new('ShaderNodeMapRange'); _hmr.inputs['From Min'].default_value = 0.0; _hmr.inputs['From Max'].default_value = 1.0
_hmr.inputs['To Min'].default_value = 0.22; _hmr.inputs['To Max'].default_value = 0.0
_hg.links.new(_hsep.outputs['Y'], _hmr.inputs['Value']); _hg.links.new(_hmr.outputs['Result'], _hp.inputs['Alpha'])


def haze_cards(tag, cx, cy, dys=(30, 45, 65, 95), w=260, h=40, rz=0.0):
    for k, dy in enumerate(dys):
        bpy.ops.mesh.primitive_plane_add(size=1)
        o = bpy.context.active_object; o.name = f'{tag}{k}'
        o.scale = (w, h, 1); o.rotation_euler = (R(90), 0, rz)
        o.location = (cx - dy * math.sin(rz), cy + dy * math.cos(rz), h / 2 - 2)
        o.data.materials.append(hazeM); o.visible_shadow = False


haze_cards('hzS', 0, 0)
haze_cards('hzS2', 0, 0, dys=(-60, -80), rz=math.pi)


# ----------------------------------------------------------------------------- dust puffs (instanced spheres)
DUSTM = mat('dust', '#D8BE98', rough=1.0)
_dp = DUSTM.node_tree.nodes['Principled BSDF']; _dp.inputs['Alpha'].default_value = 0.35
PUFF = sphere('PUFF', 0.5, DUSTM, (-999, -999, -60), seg=10)


def dust(tag, c, t, n=10, r=0.6, s=1.0):
    for i in range(n):
        o = inst(PUFF, f'{tag}{i}', c, 0, 0.001)
        a = random.uniform(0, 6.28); rr = random.uniform(0.3, 1.0) * r
        visible(o, t, t + 1.2)
        A.loc(o, t, c); A.scl(o, t, 0.05 * s)
        A.loc(o, t + 1.1, (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + random.uniform(0.1, 0.5) * r))
        A.scl(o, t + 0.5, 0.35 * s * random.uniform(0.7, 1.2)); A.scl(o, t + 1.15, 0.001)


SPARKM = mat('spark', '#FFB347', emit=8.0)
SPK = sphere('SPK', 0.01, SPARKM, (-999, -999, -60), seg=6)


def sparks(tag, c, t, n=14, r=0.5, s=1.0):
    for i in range(n):
        o = inst(SPK, f'{tag}{i}', c, 0, s)
        visible(o, t, t + 0.45)
        a = random.uniform(0, 6.28); up = random.uniform(0.2, 1.0)
        A.loc(o, t, c)
        A.loc(o, t + 0.2, (c[0] + r * 0.6 * math.cos(a), c[1] + r * 0.6 * math.sin(a), c[2] + up * r * 0.7))
        A.loc(o, t + 0.45, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + up * r * 0.2 - 0.3 * r))


# ================================================================ HOOK (0 - 5 s): flash-forward, a girder slams home, the worker panics
tH = 0.0; thow = T('hook', 'how'); tfair = T('hook', 'fair')
WH = worker('wh', (1.75, -9.45, 0), JACK_BLUE, s=0.1, heading=R(255))
pose(WH, 0, sh_L=(-40, 10, 0), el_L=(-80, 0, 0), sh_R=(0, -10, 0), el_R=(-10, 0, 0), head=(-28, 0, 15), torso=(-6, 0, 0))  # holding a pocket watch, looking up
watchH = cyl('watchH', 0.05, 0.015, BRASS, (0, -0.02, -0.02), rot=(R(90), 0, 0), parent=WH['grip_L'], seg=20)
cyl('watchHf', 0.042, 0.017, WHITE, (0, -0.022, -0.02), rot=(R(90), 0, 0), parent=WH['grip_L'], seg=20)
# a girder section swings down on a crane rope and slams onto the first floor at 0.2 s
SL = inst(GIRD, 'slam', (1.2, -8.7, 1.0), 0, 0.55); SL.rotation_euler = (0, R(90), R(70))
A.loc(SL, 0, (1.25, -8.75, 0.9)); A.loc(SL, 0.2, (1.2, -8.7, 0.02))
A.rot(SL, 0, (R(25), R(70), R(40))); A.rot(SL, 0.2, (0, R(90), R(70)))
A.scl(SL, 0.2, (0.48, 0.6, 0.6)); A.scl(SL, 0.3, (0.6, 0.52, 0.52)); A.scl(SL, 0.42, 0.55)
A.loc(SL, 0.3, (1.2, -8.7, 0.05)); A.loc(SL, 0.42, (1.2, -8.7, 0.02))
hide_keys(SL, [(1, False), (A.F(tP), True)])
dust('dH', (1.2, -8.7, 0.04), 0.2, n=16, r=0.7, s=0.5)
sparks('sH', (1.2, -8.7, 0.06), 0.2, n=18, r=0.5, s=0.8)
# worker: jolts at the slam, double-takes the watch, sweats; at "How?" he shrugs
pose(WH, 0.12, head=(-30, 0, 15), torso=(-8, 0, 0))
pose(WH, 0.3, head=(-14, 0, 8), torso=(6, 0, 0), sh_R=(-20, -60, 0), el_R=(-40, 0, 0))        # jump back
A.loc(WH['root'], 0.15, (1.75, -9.45, 0)); A.loc(WH['root'], 0.32, (1.75, -9.4, 0.035)); A.loc(WH['root'], 0.48, (1.75, -9.39, 0))
pose(WH, 0.9, head=(20, 0, 10), torso=(4, 0, 0), sh_R=(0, -10, 0), el_R=(-10, 0, 0))           # looks at the watch
pose(WH, 1.5, head=(-24, 0, 12), torso=(-4, 0, 0))                                               # back up at the tower
pose(WH, tfair, head=(16, 0, 10))                                                              # watch again
pose(WH, thow - 0.25, sh_L=(-40, 10, 0), el_L=(-80, 0, 0), sh_R=(0, -10, 0), el_R=(-10, 0, 0), head=(6, 0, 20))
pose(WH, thow + 0.1, sh_L=(-10, 70, 0), el_L=(-70, 0, 20), sh_R=(-10, -70, 0), el_R=(-70, 0, -20), head=(-6, 0, 30), torso=(0, 0, 0))   # shrug
pose(WH, thow + 0.35, sh_L=(-10, 64, 0), sh_R=(-10, -64, 0), head=(-4, 0, 26))
A.loc(WH['torso'], thow - 0.05, WH['torso'].location[:]); A.loc(WH['torso'], thow + 0.1, (0, 0, 0.99)); A.loc(WH['torso'], thow + 0.35, (0, 0, 0.95))
life(WH, 0.6, tP)
SWEAT = sphere('sweat', 0.018, mat('sweatm', '#BFE4FF', rough=0.05, coat=1.0), (0.12, -0.1, 0.3), scale=(0.8, 0.8, 1.3), parent=WH['head'])
visible(SWEAT, 1.0, tP); A.loc(SWEAT, 1.0, (0.12, -0.1, 0.3)); A.loc(SWEAT, 2.2, (0.14, -0.12, 0.12))
C.pose(0, (2.0, -10.05, 0.09), (0.4, -3.0, 3.2)); focus(0, 0.65, 2.4); lens(0, 22)
C.pose(2.0, (1.97, -9.98, 0.1), (0.35, -3.0, 3.6))
C.pose(2.4, (5.2, -9.3, 0.13), (0.5, -2.0, 5.0), cut=True); focus(2.4, 0.6, 2.4)
C.pose(tP - 0.05, (5.05, -9.18, 0.17), (0.4, -2.0, 5.8))
# second shot keeps the worker in frame foreground left at "How?"
A.loc(WH['root'], 2.39, (1.75, -9.39, 0)); A.loc(WH['root'], 2.4, (4.85, -8.85, 0)); A.rot(WH['root'], 0, (0, 0, R(255))); A.rot(WH['root'], 2.39, (0, 0, R(255))); A.rot(WH['root'], 2.4, (0, 0, R(30)))
for fc in A.fcurves(WH['root']):
    for kp in fc.keyframe_points:
        if int(round(kp.co[0])) == A.F(2.39):
            kp.interpolation = 'CONSTANT'


# ================================================================ PLAN (Paris 1887 -> the tabletop model -> pieces rain -> "No pressure")
tparis = T('plan', 'paris'); tplan = T('plan', 'plan'); ttall = T('plan', 'tall'); tover = T('plan', 'over')
tpieces = T('plan', 'pieces'); tnop = T('plan', 'no')
# shot 1: crane-up over the rooftops across the river to the empty Champ de Mars
C.pose(tP, (-7, -46.6, 2.4), (-2, -20, 2.0), cut=True); focus(tP, 30, 5.6); lens(tP, 28)
C.pose(tplan - 0.15, (-5, -45.5, 8.5), (0, 0, 1.5))

# shot 2-4: the drawing table (1:1) with the blueprint and a model tower rising out of it
XT = 300.0
rbox('t_floor', (30, 30, 0.1), wood('floorb', '#3A2416', '#5E3B22', 2), (XT, 0, -0.05), bevel=0.0)
TW_ = rbox('t_wall', (30, 0.2, 10), nmat('plaster', '#8A6A4E', '#A8876A', 3, 0.9, bump=0.3), (XT, 4.5, 5), bevel=0.0)
rbox('t_top', (3.2, 2.0, 0.08), TABLEW, (XT, 0.6, 0.95), bevel=0.02)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f't_leg{sx}{sy}', 0.05, 0.92, TABLEW, (XT + sx * 1.45, 0.6 + sy * 0.85, 0.46), seg=10)
rbox('t_paper', (1.6, 1.1, 0.004), BLUEP, (XT, 0.55, 0.993), rot=(0, 0, R(-4)), bevel=0.0)
rbox('t_paper2', (0.9, 0.7, 0.003), PAPER, (XT - 1.05, 0.9, 0.992), rot=(0, 0, R(12)), bevel=0.0)
cyl('t_ink', 0.05, 0.08, BLACK, (XT + 1.1, 1.2, 1.03), seg=14)
cyl('t_pencil', 0.008, 0.28, wood('pencil', '#C88A3A', '#E0A85A', 20), (XT + 0.75, 0.2, 1.0), rot=(R(90), 0, R(30)), seg=8)
rbox('t_ruler', (0.6, 0.05, 0.006), wood('ruler', '#C9A46A', '#E3C58E', 30), (XT - 0.6, 0.2, 0.995), rot=(0, 0, R(-20)), bevel=0.0)
# brass lamp with a warm glowing shade
lamp = empty('t_lamp', (XT + 1.25, 1.35, 0.99))
cyl('t_lb', 0.12, 0.04, BRASS, (0, 0, 0.02), parent=lamp, seg=16)
beam('t_lp', (0, 0, 0), (0, 0, 0.6), 0.02, parent=lamp).data = BEAMME
cone('t_ls', 0.17, 0.08, 0.16, mat('shade', '#2F6B3A', rough=0.4), (0, 0, 0.62), parent=lamp, seg=20)
sphere('t_bulb', 0.05, GLOWW, (0, 0, 0.56), parent=lamp, seg=12)
pl = bpy.data.lights.new('t_pl', 'POINT'); pl.energy = 45; pl.color = hexrgb('#FFC98A')[:3]; pl.shadow_soft_size = 0.2
_link(bpy.data.objects.new('t_pl', pl)).location = (XT + 1.25, 1.35, 1.5)
kl = bpy.data.lights.new('t_key', 'AREA'); kl.energy = 260; kl.size = 2.5; kl.color = hexrgb('#FFD8A8')[:3]
ko = _link(bpy.data.objects.new('t_key', kl)); ko.location = (XT - 2.5, -2.0, 3.2); ko.rotation_euler = (R(50), 0, R(-50))
rl = bpy.data.lights.new('t_rim', 'AREA'); rl.energy = 120; rl.size = 2.0; rl.color = hexrgb('#9DBEFF')[:3]
ro = _link(bpy.data.objects.new('t_rim', rl)); ro.location = (XT + 1.5, 3.5, 2.6); ro.rotation_euler = (R(-60), 0, R(150))
MT, MPARTS = tower('mt', (XT + 0.05, 0.55, 1.0), s=0.045, dz_leg=1.5, dz_top=2.4)


def HM(t):
    u = max(0.0, min(1.0, (t - tplan - 0.1) / (ttall - tplan + 0.3)))
    return -1 if t < tplan - 0.15 else 31.0 * (u * u * (3 - 2 * u))


growth(MPARTS, HM, 0, DUR)
A.rot(MT, tplan, (0, 0, R(-20))); A.rot(MT, tnop + 1.0, (0, 0, R(25)))
# 18,000 pieces: little iron pieces rain onto the table in staggered arcs and pile up (instanced)
PIECE = rbox('PIECE', (0.07, 0.012, 0.012), IRON, (-999, -999, -60), bevel=0.002)
for i in range(260):
    t0 = tover - 0.25 + (i / 260) * 1.6
    px, py = XT + random.uniform(-1.45, 1.45), 0.6 + random.uniform(-0.9, 0.9)
    if abs(px - XT - 0.05) < 0.5 and abs(py - 0.55) < 0.4:
        px += 0.7
    o = inst(PIECE, f'pc{i}', (px, py, 2.4), 0, 1.0)
    visible(o, t0, tRe)
    zrest = 1.0 + 0.012 * random.randint(0, 4)
    A.loc(o, t0, (px + random.uniform(-0.3, 0.3), py - 0.3, 1.9 + random.uniform(0, 0.4)))
    A.loc(o, t0 + 0.35, (px, py, zrest))
    A.rot(o, t0, (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6))); A.rot(o, t0 + 0.35, (0, 0, random.uniform(0, 6.28)))
WT = worker('wt', (XT - 1.05, -0.55, 0), JACK_GREY, TROUS2, s=1.0, heading=R(-35), apron=True)
pose(WT, 0, **REST)
pose(WT, tover, head=(10, 0, -10), torso=(-4, 0, 0))
pose(WT, tnop - 0.2, head=(4, 0, -20), sh_R=(-20, -10, 0), el_R=(-110, 0, 0))                  # tugs his collar: gulp
pose(WT, tnop + 0.15, head=(-6, 0, -26), torso=(-3, 0, 0), sh_R=(-25, -14, 0), el_R=(-125, 0, 0))
pose(WT, tnop + 0.5, head=(0, 0, -30), sh_R=(-22, -12, 0), el_R=(-118, 0, 0))
A.scl(WT['mouth'], tnop, (1, 1, 1)); A.scl(WT['mouth'], tnop + 0.15, (0.6, 1, 2.0)); A.scl(WT['mouth'], tnop + 0.45, (0.9, 1, 0.7))
A.loc(WT['brows'], tnop, WT['brows'].location[:]); A.loc(WT['brows'], tnop + 0.15, (0, -0.155, 0.345))
life(WT, tP, tC)
SW2 = sphere('sweat2', 0.016, mat('sweatm2', '#BFE4FF', rough=0.05, coat=1.0), (0.13, -0.1, 0.3), scale=(0.8, 0.8, 1.3), parent=WT['head'])
visible(SW2, tnop, tC); A.loc(SW2, tnop, (0.13, -0.1, 0.32)); A.loc(SW2, tnop + 0.9, (0.15, -0.12, 0.14))
C.pose(tplan - 0.08, (XT + 1.05, -1.25, 1.12), (XT + 0.05, 0.55, 1.15), cut=True); focus(tplan - 0.08, 2.1, 2.2); lens(tplan - 0.08, 32)
C.pose(ttall + 0.3, (XT + 0.8, -1.0, 1.45), (XT + 0.05, 0.55, 1.75))
C.pose(tover - 0.1, (XT - 0.4, -1.9, 2.2), (XT, 0.5, 1.15), cut=True); focus(tover - 0.1, 2.9, 3.2)
C.pose(tnop - 0.3, (XT - 0.25, -1.75, 2.0), (XT, 0.5, 1.1))
C.pose(tnop - 0.25, (XT - 0.2, -2.25, 1.55), (XT - 1.05, -0.55, 1.55), cut=True); focus(tnop - 0.25, 1.75, 2.0)
C.pose(tC - 0.05, (XT - 0.3, -2.05, 1.56), (XT - 1.05, -0.55, 1.57))


# ================================================================ CATCH (legs rise, leaning; the ghost floor; a ticking watch)
tmeet = T('catch', 'meet'); tair = T('catch', 'air'); tclock = T('catch', 'clock')
C.pose(tC, (0.6, -2.0, 34.0), (0, 0, 0), cut=True); focus(tC, 33, 6.0); lens(tC, 30)                # god's-eye view
C.pose(tC + 1.9, (0.2, -1.0, 27.0), (0, 0, 0))
C.pose(tC + 2.0, (0.8, -19.0, 1.2), (0, 0, 3.2), cut=True); focus(tC + 2.0, 17.0, 5.6); lens(tC + 2.0, 18)   # low, between the legs
C.pose(tclock - 0.12, (0.35, -17.0, 1.5), (0, 0, 4.2))
# the watch close-up (1:1 set, blurred workshop behind)
XW = 600.0
rbox('w_bg', (12, 0.2, 8), nmat('wbg', '#3A2618', '#6A4A30', 2, 0.9, bump=0.2), (XW, 3.0, 2), bevel=0.0)
rbox('w_tab', (6, 4, 0.1), TABLEW, (XW, 0.5, 0.9), bevel=0.02)
wk = empty('wk', (XW, 0.0, 1.05)); wk.rotation_euler = (R(70), 0, R(8))
cyl('wk_case', 0.16, 0.05, BRASS, (0, 0, 0), parent=wk, seg=40)
torus('wk_rim', 0.16, 0.014, BRASS, (0, 0, 0.026), parent=wk, seg=40)
cyl('wk_face', 0.145, 0.052, mat('wface', '#F4ECDC', rough=0.4), (0, 0, 0.002), parent=wk, seg=40)
for k in range(12):
    a = k * math.pi / 6
    rbox(f'wk_tick{k}', (0.012, 0.03 if k % 3 else 0.045, 0.004), BLACK, (0.12 * math.sin(a), 0.12 * math.cos(a), 0.029), rot=(0, 0, -a), bevel=0.0, parent=wk)
cyl('wk_crown', 0.025, 0.04, BRASS, (0, 0.18, 0), rot=(R(90), 0, 0), parent=wk, seg=12)
torus('wk_bow', 0.04, 0.008, BRASS, (0, 0.225, 0), rot=(0, R(90), 0), parent=wk, seg=16)
hm = empty('wk_hm', (0, 0, 0.03), parent=wk); hh_ = empty('wk_hh', (0, 0, 0.032), parent=wk)
rbox('wk_m', (0.008, 0.11, 0.003), BLACK, (0, 0.05, 0), bevel=0.0, parent=hm)
rbox('wk_h', (0.012, 0.07, 0.003), BLACK, (0, 0.03, 0), bevel=0.0, parent=hh_)
A.spin_forever(hm, tclock - 0.2, tK, axis=2, turns=-3.0); A.spin_forever(hh_, tclock - 0.2, tK, axis=2, turns=-0.25)
A.loc(wk, tclock - 0.2, (XW, 0.0, 1.05)); A.loc(wk, tclock + 0.1, (XW, 0.0, 1.09)); A.loc(wk, tclock + 0.3, (XW, 0.0, 1.05))
wl = bpy.data.lights.new('w_key', 'AREA'); wl.energy = 70; wl.size = 1.2; wl.color = hexrgb('#FFD3A0')[:3]
wlo = _link(bpy.data.objects.new('w_key', wl)); wlo.location = (XW - 1.0, -1.2, 2.0); wlo.rotation_euler = (R(45), 0, R(-40))
C.pose(tclock - 0.1, (XW + 0.1, -0.55, 1.32), (XW, 0.0, 1.06), cut=True); focus(tclock - 0.1, 0.62, 2.0); lens(tclock - 0.1, 45)
C.pose(tK - 0.05, (XW + 0.02, -0.42, 1.25), (XW, 0.0, 1.06))


# ================================================================ KIT (drawings -> 0.1 mm -> workshop -> the giant kit arrives)
tdrawn = T('kit', 'drawn'); ttenth = T('kit', 'tenth'); twork = T('kit', 'workshop'); tsite = T('kit', 'site')
XK = 200.0
rbox('k_floor', (40, 30, 0.1), nmat('kfloor', '#6A5A48', '#8A7860', 4, 0.9, bump=0.4), (XK, 0, -0.05), bevel=0.0)
KW_ = rbox('k_wall', (40, 0.3, 9), nmat('kwall', '#7A5E48', '#9C7C60', 2, 0.9, bump=0.4), (XK, 6.0, 4.5), bevel=0.0)
for k in range(6):                                                    # tall windows with warm light
    rbox(f'k_win{k}', (1.6, 0.1, 3.4), mat('kwin', '#FFE2B5', emit=2.2), (XK - 12 + k * 4.8, 5.84, 4.2), bevel=0.0)
kk = bpy.data.lights.new('k_sun', 'AREA'); kk.energy = 900; kk.size = 10; kk.color = hexrgb('#FFCF9A')[:3]
kko = _link(bpy.data.objects.new('k_sun', kk)); kko.location = (XK, 4.5, 6.0); kko.rotation_euler = (R(-55), 0, 0)
kf = bpy.data.lights.new('k_fill', 'AREA'); kf.energy = 420; kf.size = 6; kf.color = hexrgb('#A8C4FF')[:3]
kfo = _link(bpy.data.objects.new('k_fill', kf)); kfo.location = (XK - 3, -5, 4); kfo.rotation_euler = (R(55), 0, R(-25))
# drafting board with a draughtsman whose pencil draws lines
board = empty('k_board', (XK - 3.0, 0.8, 1.0)); board.rotation_euler = (R(62), 0, 0)
rbox('k_bd', (1.6, 1.1, 0.04), TABLEW, (0, 0, 0), bevel=0.01, parent=board)
rbox('k_sheet', (1.4, 0.95, 0.004), PAPER, (0, 0, 0.022), bevel=0.0, parent=board)
for sx in (-1, 1):
    beam(f'k_bl{sx}', (XK - 3.0 + sx * 0.7, 1.0, 0), (XK - 3.0 + sx * 0.7, 1.0, 0.95), 0.05, me=BEAMW)
LINEM = mat('ink', '#1C2A55', rough=0.5)
lines = [((-0.55, -0.35), (-0.15, 0.4)), ((0.55, -0.35), (0.15, 0.4)), ((-0.42, -0.1), (0.42, -0.1)), ((-0.3, 0.12), (0.3, 0.12)),
         ((-0.42, -0.1), (0.3, 0.12)), ((0.42, -0.1), (-0.3, 0.12)), ((-0.55, -0.35), (0.55, -0.35))]
pen = empty('k_pen', (0, 0, 0.03), parent=board)
cyl('k_pencil', 0.009, 0.2, wood('pencil2', '#C88A3A', '#E0A85A', 20), (0, 0, 0.1), rot=(R(20), 0, 0), parent=pen, seg=8)
for i, (p, q) in enumerate(lines):
    t0 = tK + 0.1 + i * 0.27
    ln = beam(f'k_ln{i}', (p[0], p[1], 0.026), (q[0], q[1], 0.026), 0.006, parent=board); ln.data = BEAMME.copy(); ln.data.materials[0] = LINEM
    L = ln.scale[2]
    A.scl(ln, t0, (0.006, 0.006, 0.001)); A.scl(ln, t0 + 0.25, (0.006, 0.006, L))
    A.loc(pen, t0, (p[0], p[1], 0.03)); A.loc(pen, t0 + 0.25, (q[0], q[1], 0.03))
WD = worker('wd', (XK - 3.05, -0.25, 0), JACK_BROWN, TROUS, s=1.0, cap=False, heading=0)
pose(WD, tK, sh_R=(-55, -5, 0), el_R=(-50, 0, 0), sh_L=(-30, 15, 0), el_L=(-70, 0, 0), torso=(14, 0, 0), head=(18, 0, 0))
t = tK + 0.1; k = 0
while t < twork:
    pose(WD, t, sh_R=(-55 + (6 if k % 2 else -4), -5 + (8 if k % 3 else -6), 0), head=(18, 0, (4 if k % 2 else -3))); t += 0.27; k += 1
life(WD, tK, twork)
C.pose(tK, (XK - 2.15, -0.9, 1.75), (XK - 3.0, 0.75, 1.0), cut=True); focus(tK, 1.75, 2.0); lens(tK, 32)
C.pose(ttenth - 0.12, (XK - 2.45, -0.75, 1.62), (XK - 3.0, 0.8, 1.0))
# macro: calipers close on a rivet hole in an iron plate (0.1 mm)
cal = empty('k_cal', (XK + 3.0, 0.3, 1.05))
rbox('k_plate', (0.5, 0.3, 0.02), IRON, (XK + 3.0, 0.3, 1.0), bevel=0.004)
for k in range(5):
    cyl(f'k_hole{k}', 0.012, 0.022, BLACK, (XK + 2.82 + k * 0.09, 0.3, 1.0), seg=12)
rbox('k_calbar', (0.4, 0.01, 0.03), STEEL, (0, 0, 0.0), bevel=0.003, parent=cal)
rbox('k_jawA', (0.012, 0.01, 0.07), STEEL, (-0.15, 0, -0.04), bevel=0.002, parent=cal)
jb = rbox('k_jawB', (0.012, 0.01, 0.07), STEEL, (0.15, 0, -0.04), bevel=0.002, parent=cal)
A.loc(cal, ttenth - 0.1, (XK + 3.0, 0.3, 1.075)); A.loc(cal, twork, (XK + 3.0, 0.3, 1.06))
A.loc(jb, ttenth - 0.1, (0.15, 0, -0.04)); A.loc(jb, ttenth + 0.35, (-0.12, 0, -0.04)); A.loc(jb, ttenth + 0.5, (-0.126, 0, -0.04)); A.loc(jb, ttenth + 0.62, (-0.124, 0, -0.04))
C.pose(ttenth - 0.1, (XK - 2.85, 0.36, 1.26), (XK - 3.0, 0.8, 1.0), cut=True); focus(ttenth - 0.1, 0.5, 3.2); lens(ttenth - 0.1, 45)
C.pose(twork - 0.18, (XK - 2.98, 0.45, 1.2), (XK - 3.02, 0.8, 1.0))
# workshop hall: rows of finished girder sections on trestles, a steam drill press, a worker
for r_ in range(3):
    for k in range(7):
        g = inst(GIRD, f'kg{r_}_{k}', (XK + 6 + k * 1.5, -1.0 + r_ * 1.8, 0.62), 0, 1.6); g.rotation_euler = (R(90), 0, R(90))
        beam(f'kt{r_}{k}', (XK + 6 + k * 1.5, -1.0 + r_ * 1.8, 0), (XK + 6 + k * 1.5, -1.0 + r_ * 1.8, 0.5), 0.12, me=BEAMW)
dp = empty('k_drill', (XK + 4.5, 2.6, 0))
rbox('k_dbase', (0.8, 0.6, 0.9), IRON2, (0, 0, 0.45), bevel=0.04, parent=dp)
beam('k_dcol', (0, 0.2, 0.9), (0, 0.2, 2.4), 0.14, parent=dp)
rbox('k_dhead', (0.35, 0.5, 0.3), IRON2, (0, -0.05, 2.2), bevel=0.04, parent=dp)
bit = cyl('k_bit', 0.02, 0.4, STEEL, (0, -0.15, 1.9), parent=dp, seg=8)
A.spin_forever(bit, 0, DUR, axis=2, turns=120)
belt = cyl('k_wheel', 0.25, 0.06, STEEL, (0, 0.2, 2.55), rot=(R(90), 0, 0), parent=dp, seg=24)
A.spin_forever(belt, 0, DUR, axis=2, turns=80)
WK2 = worker('wk2', (XK + 4.5, 1.95, 0), JACK_BLUE, TROUS, s=1.0, heading=R(180), apron=True)
pose(WK2, twork - 0.3, sh_L=(-50, 10, 0), el_L=(-40, 0, 0), sh_R=(-50, -10, 0), el_R=(-40, 0, 0), torso=(10, 0, 0), head=(12, 0, 0))
pose(WK2, twork + 0.7, sh_L=(-60, 10, 0), torso=(14, 0, 0), head=(20, 0, 8))
pose(WK2, tsite - 0.3, head=(4, 0, -30), torso=(4, 0, -10))
life(WK2, twork - 0.3, tsite)
sparks('skd', (XK + 4.5, 2.45, 1.0), twork + 0.3, n=18, r=0.5)
sparks('skd2', (XK + 4.5, 2.45, 1.0), twork + 1.1, n=14, r=0.45)
C.pose(twork - 0.12, (XK + 3.0, -3.0, 1.6), (XK + 7.5, 1.0, 0.55), cut=True); focus(twork - 0.12, 4.0, 3.2); lens(twork - 0.12, 28)
C.pose(tsite - 0.66, (XK + 4.4, -2.8, 1.85), (XK + 8.5, 0.8, 0.5))
# the giant kit: a horse-drawn cart rolls onto the site and its pieces fly up onto a leg on arcs
cart = empty('cart', (-8, -10.5, 0)); cart.scale = (0.1, 0.1, 0.1); cart.rotation_euler = (0, 0, R(20))
rbox('cart_bed', (3.0, 1.5, 0.12), TIMBER, (0, 0, 0.75), bevel=0.02, parent=cart)
for sx in (-1, 1):
    for sy in (-1, 1):
        wh = empty(f'cart_w{sx}{sy}', (sx * 1.0, sy * 0.8, 0.45), parent=cart); wh.rotation_euler = (R(90), 0, 0)
        torus(f'cart_wr{sx}{sy}', 0.42, 0.04, TIMBER2, (0, 0, 0), parent=wh, seg=24)
        for k in range(6):
            a = k * math.pi / 6
            beam(f'cart_sp{sx}{sy}{k}', (-0.4 * math.cos(a), -0.4 * math.sin(a), 0), (0.4 * math.cos(a), 0.4 * math.sin(a), 0), 0.03, me=BEAMW, parent=wh)
        A.spin_forever(wh, tsite - 0.6, tkit + 0.3, axis=2, turns=-1.2)
beam('cart_shaft', (1.5, 0, 0.7), (3.4, 0, 0.75), 0.06, me=BEAMW, parent=cart)
hr = empty('horse', (4.2, 0, 0), parent=cart)
capsule('horse_b', 0.36, 1.4, HORSE, (0.7, 0, 1.25), rot=(0, R(90), 0), parent=hr)
limb('horse_n', (0.75, 0, 1.4), (1.05, 0, 2.0), 0.18, HORSE, parent=hr)
rbox('horse_h', (0.55, 0.22, 0.24), HORSE, (1.3, 0, 2.05), rot=(0, R(25), 0), bevel=0.08, parent=hr)
sphere('horse_mane', 0.1, HAIR, (0.9, 0, 1.95), scale=(2.5, 0.6, 1.0), parent=hr, seg=10)
limb('horse_tail', (-0.75, 0, 1.4), (-0.95, 0, 0.8), 0.06, HAIR, parent=hr)
hlegs = []
for i, (lx, ly) in enumerate(((0.45, -0.2), (0.45, 0.2), (-0.5, -0.2), (-0.5, 0.2))):
    lg = empty(f'horse_l{i}', (lx, ly, 1.05), parent=hr)
    limb(f'horse_lg{i}', (0, 0, 0), (0, 0, -0.95), 0.07, HORSE, parent=lg)
    rbox(f'horse_hf{i}', (0.12, 0.12, 0.08), BLACK, (0, 0, -1.0), bevel=0.02, parent=lg)
    hlegs.append(lg)
t = tsite - 0.6; k = 0
while t < tkit + 0.5:
    for i, lg in enumerate(hlegs):
        ph = (k + (i in (1, 2))) % 2
        A.rot(lg, t, (0, R(22 if ph else -22), 0))
    A.loc(hr, t, (4.2, 0, 0.06 if k % 2 else 0.0)); t += 0.2; k += 1
for o in [cart] + list(cart.children_recursive):
    hide_keys(o, [(1, True), (A.F(tsite - 0.6), False), (A.F(tRv), True)])
A.loc(cart, tsite - 0.6, (-9.2, -12.2, 0)); A.loc(cart, tkit + 0.2, (-6.6, -9.6, 0))
for k in range(5):                                                 # load on the cart flies up to leg 0
    ld = inst(GIRD, f'cart_ld{k}', (-6.6, -9.6, 0.1), 0, 1.0)
    ld.rotation_euler = (R(90), 0, R(20))
    hide_keys(ld, [(1, True), (A.F(tsite - 0.6), False), (A.F(tkit + 0.6 + 0.1 * k), True)])
    tA = tsite - 0.6; tB = tkit - 0.25 + 0.12 * k
    A.loc(ld, tA, (-9.2 + 0.05 * k, -12.2, 0.1 + 0.03 * k)); A.loc(ld, tB, (-6.6 + 0.05 * k, -9.6, 0.1 + 0.03 * k))
    tgt = corners(4.6 + 0.12 * k, -1, -1)[1]
    A.fly_arc(ld, tB, tB + 0.55, (-6.6 + 0.05 * k, -9.6, 0.1 + 0.03 * k), (tgt.x, tgt.y, tgt.z), lift=1.2, spin=(R(90), R(60), R(140)))
C.pose(tsite - 0.6, (-9.6, -14.6, 0.55), (-5.0, -6.0, 3.0), cut=True); focus(tsite - 0.6, 4.2, 3.0); lens(tsite - 0.6, 24)
C.pose(tRv - 0.05, (-9.0, -13.6, 1.4), (-4.3, -5.6, 3.9))


# ================================================================ RIVETS (four men per rivet: heats, holds, shapes, swings)
theat = T('rivets', 'heats'); thold = T('rivets', 'holds'); tshape = T('rivets', 'shapes'); tswing = T('rivets', 'swings')
XR = 400.0
rbox('r_floor', (40, 30, 0.1), DIRT, (XR, 0, -0.05), bevel=0.0)
rbox('r_back', (60, 0.3, 14), SKYM, (XR, 14, 6), bevel=0.0)
for k in range(9):                                                   # out-of-focus lattice behind (the tower)
    g = inst(GIRD, f'r_bgg{k}', (XR - 8 + k * 2.2, 8 + random.uniform(-1, 1), random.uniform(0, 3)), 0, 4.0)
    g.rotation_euler = (R(90), R(random.uniform(-30, 30)), R(90))
# a big lattice girder at chest height with plates and rivet heads (instanced)
GZ = 1.25
for sy in (-0.22, 0.22):
    beam(f'r_fl{sy}', (XR - 3.5, sy, GZ - 0.25), (XR + 3.5, sy, GZ - 0.25), 0.1)
    beam(f'r_fu{sy}', (XR - 3.5, sy, GZ + 0.25), (XR + 3.5, sy, GZ + 0.25), 0.1)
for k in range(14):
    x0 = XR - 3.5 + k * 0.5
    for sy in (-0.22, 0.22):
        beam(f'r_d{k}{sy}', (x0, sy, GZ - 0.25), (x0 + 0.5, sy, GZ + 0.25), 0.045)
RIV = sphere('RIV', 0.018, IRON2, (-999, -999, -60), scale=(1, 0.6, 1), seg=8)
for k in range(56):
    inst(RIV, f'r_rv{k}', (XR - 3.45 + k * 0.125, -0.28, GZ + 0.25 + (0.035 if k % 2 else -0.035)), 0, 1.0)
for xx in (-1.6, 0.0, 1.6):
    beam(f'r_tr{xx}', (XR + xx, 0, 0), (XR + xx, 0, GZ - 0.3), 0.14, me=BEAMW)
# the forge
fg = empty('r_forge', (XR - 2.6, -0.9, 0))
cyl('r_fb', 0.38, 0.22, IRON2, (0, 0, 0.75), parent=fg, seg=20)
for k in range(3):
    a = k * 2.1
    beam(f'r_fl{k}', (0.3 * math.cos(a), 0.3 * math.sin(a), 0), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.7), 0.04, parent=fg)
COALG = mat('coalglow', '#FF5A14', emit=3.0)
for k in range(22):
    a = random.uniform(0, 6.28); r = random.uniform(0, 0.3)
    sphere(f'r_coal{k}', random.uniform(0.04, 0.07), COALG if k % 3 else COAL, (r * math.cos(a), r * math.sin(a), 0.86), parent=fg, seg=8)
t = 0
while t < DUR:                                                       # coals flicker
    key_emit(COALG, t, random.uniform(2.2, 4.2)); t += 0.18
fl = bpy.data.lights.new('r_fire', 'POINT'); fl.energy = 60; fl.color = hexrgb('#FF8A3A')[:3]; fl.shadow_soft_size = 0.3
flo = _link(bpy.data.objects.new('r_fire', fl)); flo.location = (XR - 2.6, -0.9, 1.15)
rk = bpy.data.lights.new('r_key', 'AREA'); rk.energy = 380; rk.size = 4; rk.color = hexrgb('#FFD3A0')[:3]
rko = _link(bpy.data.objects.new('r_key', rk)); rko.location = (XR + 3, -4, 4); rko.rotation_euler = (R(50), 0, R(35))
rr_ = bpy.data.lights.new('r_rim', 'AREA'); rr_.energy = 300; rr_.size = 3; rr_.color = hexrgb('#FFE0B0')[:3]
rro = _link(bpy.data.objects.new('r_rim', rr_)); rro.location = (XR - 1, 4, 3); rro.rotation_euler = (R(-60), 0, R(180))
# four men
W1 = worker('rw1', (XR - 2.0, -0.95, 0), JACK_BROWN, TROUS, heading=R(-20), apron=True)    # heater
W2 = worker('rw2', (XR - 0.75, -0.85, 0), JACK_BLUE, TROUS2, heading=R(0))                 # holder
W3 = worker('rw3', (XR + 0.45, -0.85, 0), JACK_GREY, TROUS, heading=R(0))                  # shaper
W4 = worker('rw4', (XR + 1.75, -1.0, 0), JACK_BLUE, TROUS, heading=R(25))                  # swinger
for w_ in (W1, W2, W3, W4):
    pose(w_, tRv, **REST); life(w_, tRv, tRe, look=[(tRv + random.uniform(0.2, 0.8), (10, random.uniform(-15, 15)))])
# heater: tongs with a glowing rivet, lifts it out of the coals on "heats"
tg = empty('rw1_tongs', (0, 0, 0), parent=W1['grip_R'])
beam('rw1_t1', (0, 0, 0), (0, -0.55, -0.15), 0.015, parent=tg); beam('rw1_t2', (0.015, 0, 0), (0.015, -0.55, -0.15), 0.015, parent=tg)
rivH = sphere('rw1_riv', 0.025, GLOWHOT, (0.008, -0.56, -0.16), scale=(1, 1, 1.4), parent=tg, seg=10)
pose(W1, tRv, sh_R=(-35, -20, 0), el_R=(-30, 0, 0), head=(16, 0, 20), torso=(10, 0, 8))
pose(W1, theat - 0.3, sh_R=(-30, -22, 0), el_R=(-20, 0, 0), torso=(14, 0, 12))                 # anticipation: reaches in
pose(W1, theat + 0.15, sh_R=(-80, -10, 0), el_R=(-60, 0, 0), torso=(0, 0, -8), head=(4, 0, -25))  # lifts the hot rivet toward the girder
pose(W1, thold, sh_R=(-75, -8, 0), el_R=(-55, 0, 0), head=(2, 0, -30))
key_emit(GLOWHOT, theat - 0.2, 3.0); key_emit(GLOWHOT, theat + 0.1, 9.0); key_emit(GLOWHOT, tswing + 0.3, 5.0)
sparks('rsk1', (XR - 2.6, -0.9, 0.95), theat, n=16, r=0.45)
# holder: pushes a heavy dolly bar against the far side on "holds"
dl = beam('rw2_dolly', (0, 0, 0), (0, -0.05, -0.5), 0.05, parent=W2['grip_R'])
pose(W2, thold - 0.3, sh_R=(-30, -10, 0), el_R=(-30, 0, 0), torso=(-4, 0, 0))
pose(W2, thold + 0.05, sh_R=(-95, -10, 0), el_R=(-35, 0, 0), sh_L=(-90, 10, 0), el_L=(-40, 0, 0), torso=(12, 0, 0), head=(6, 0, 0))
pose(W2, thold + 0.25, sh_R=(-88, -10, 0), el_R=(-30, 0, 0), torso=(9, 0, 0))
# shaper: places the snap tool on the rivet head on "shapes"
sn = cyl('rw3_snap', 0.025, 0.28, STEEL, (0, -0.05, -0.12), rot=(R(80), 0, 0), parent=W3['grip_R'], seg=10)
pose(W3, tshape - 0.3, sh_R=(-30, -10, 0), el_R=(-40, 0, 0), head=(12, 0, 0))
pose(W3, tshape + 0.05, sh_R=(-80, -5, 0), el_R=(-50, 0, 0), sh_L=(-70, 5, 0), el_L=(-60, 0, 0), torso=(10, 0, 0), head=(16, 0, -10))
pose(W3, tshape + 0.25, sh_R=(-76, -5, 0), el_R=(-46, 0, 0))
# swinger: big wind-up (anticipation) then the sledgehammer slams on "swings"; everyone flinches
hmr = empty('rw4_hammer', (0, 0, 0), parent=W4['grip_R'])
beam('rw4_hh', (0, 0, 0), (0, 0, -0.75), 0.03, me=BEAMW, parent=hmr)
rbox('rw4_hd', (0.12, 0.22, 0.1), STEEL, (0, 0, -0.78), bevel=0.02, parent=hmr)
pose(W4, tshape, sh_R=(-20, -10, 0), el_R=(-30, 0, 0), head=(6, 0, 20))
pose(W4, tswing - 0.45, sh_R=(-150, -20, 0), el_R=(-70, 0, 0), sh_L=(-120, 20, 0), torso=(-14, 0, 10), head=(-4, 0, 25))  # wind-up
pose(W4, tswing - 0.3, sh_R=(-170, -20, 0), el_R=(-80, 0, 0), torso=(-18, 0, 12))
pose(W4, tswing + 0.08, sh_R=(-70, -30, 0), el_R=(-5, 0, 0), sh_L=(-60, 25, 0), torso=(16, 0, 6), head=(14, 0, 20))       # SLAM
pose(W4, tswing + 0.25, sh_R=(-78, -30, 0), el_R=(-10, 0, 0), torso=(12, 0, 6))
pose(W4, tswing + 0.6, sh_R=(-40, -20, 0), el_R=(-30, 0, 0), torso=(2, 0, 0), head=(4, 0, 0))
A.rot(W4['grip_R'], 0, (R(80), 0, 0))
sparks('rsk2', (XR + 0.95, -0.3, GZ + 0.25), tswing + 0.08, n=26, r=0.7)
for w_, dz in ((W1, 0.02), (W2, 0.03), (W3, 0.035)):
    A.loc(w_['root'], tswing + 0.05, w_['root'].location[:])
    lx, ly, lz = w_['root'].location
    A.loc(w_['root'], tswing + 0.16, (lx, ly - 0.03, lz + dz)); A.loc(w_['root'], tswing + 0.4, (lx, ly, lz))
    A.rot(w_['head'], tswing + 0.05, (R(4), 0, R(-20))); A.rot(w_['head'], tswing + 0.18, (R(-10), 0, R(-35))); A.rot(w_['head'], tswing + 0.6, (R(4), 0, R(-25)))
C.pose(tRv, (XR - 3.6, -3.6, 1.55), (XR - 1.2, 0, 1.25), cut=True); focus(tRv, 3.6, 2.8); lens(tRv, 28)
C.pose(theat - 0.1, (XR - 2.8, -3.3, 1.45), (XR - 0.8, 0, 1.2))
C.pose(theat - 0.05, (XR - 2.0, -2.4, 1.15), (XR - 1.6, -0.6, 1.25), cut=True); focus(theat - 0.05, 1.9, 2.2); lens(theat - 0.05, 32)
C.pose(tshape - 0.1, (XR - 0.9, -2.5, 1.2), (XR - 0.6, -0.4, 1.3))
C.pose(tshape - 0.05, (XR + 0.6, -2.3, 0.75), (XR + 1.0, -0.4, 1.45), cut=True); focus(tshape - 0.05, 2.05, 2.4); lens(tshape - 0.05, 26)
C.pose(tswing + 0.07, (XR + 0.75, -2.15, 0.78), (XR + 1.0, -0.4, 1.4))
C.pose(tswing + 0.1, (XR + 0.68, -2.2, 0.73), (XR + 1.0, -0.4, 1.36))      # impact jolt
C.pose(tswing + 0.22, (XR + 0.78, -2.13, 0.79), (XR + 1.0, -0.4, 1.41))
C.pose(tL - 0.05, (XR + 0.95, -2.0, 0.85), (XR + 0.9, -0.4, 1.4))


# ================================================================ LEGS (wooden towers -> sand boxes -> jacks -> cranes climb)
twood = T('legs', 'wooden'); tsand = T('legs', 'sand'); tlower = T('legs', 'lowered'); tjacks = T('legs', 'jacks')
tfixed = T('legs', 'fixed'); tclimb = T('legs', 'climbed')
C.pose(tL, (7.5, -11.5, 0.8), (0, 0, 4.2), cut=True); focus(tL, 13, 5.0); lens(tL, 24)
C.pose(tsand - 0.12, (5.6, -10.5, 2.6), (0, 0, 4.8))
# sand box close-up (1:1): a timber tower top, a box of sand, the beam end on a plate sinking as sand runs out
XB = 500.0
rbox('b_bg', (40, 0.3, 20), SKYM, (XB, 9, 6), bevel=0.0)
for k in range(5):
    g = inst(GIRD, f'b_bgg{k}', (XB - 5 + k * 2.5, 5, random.uniform(0, 2.5)), 0, 3.5); g.rotation_euler = (R(90), R(random.uniform(-40, 40)), 0)
for sx in (-0.6, 0.6):
    for sy in (-0.6, 0.6):
        beam(f'b_post{sx}{sy}', (XB + sx, sy, -2), (XB + sx, sy, 1.0), 0.16, me=BEAMW)
for k in range(3):
    beam(f'b_cross{k}', (XB - 0.6, -0.6, -1.5 + k * 0.8), (XB + 0.6, -0.6, -0.7 + k * 0.8), 0.08, me=BEAMW)
rbox('b_deck', (1.6, 1.6, 0.1), TIMBER2, (XB, 0, 1.05), bevel=0.01)
box = empty('b_box', (XB, 0, 1.1))
for i, (sz, lc) in enumerate((((1.0, 0.06, 0.5), (0, -0.47, 0.25)), ((1.0, 0.06, 0.5), (0, 0.47, 0.25)),
                              ((0.06, 1.0, 0.5), (-0.47, 0, 0.25)), ((0.06, 1.0, 0.5), (0.47, 0, 0.25)))):
    rbox(f'b_side{i}', sz, TIMBER, lc, bevel=0.01, parent=box)
sandtop = rbox('b_sandtop', (0.88, 0.88, 0.04), SAND, (XB, 0, 1.52), bevel=0.01)
plate = rbox('b_plate', (0.7, 0.7, 0.05), STEEL, (XB, 0, 1.56), bevel=0.01)
gb = beam('b_girder', (XB, 0, 1.6), (XB - 3.5, 0.0, 4.4), 0.32)
hatch = rbox('b_hatch', (0.14, 0.02, 0.1), TIMBER2, (XB + 0.1, -0.505, 1.18), bevel=0.005)
stream = cyl('b_stream', 0.03, 1.0, SAND, (XB + 0.1, -0.55, 0.65), seg=8)
pile = cone('b_pile', 0.5, 0.0, 0.4, SAND, (XB + 0.1, -0.75, 1.1), seg=24)
for o in (stream,):
    hide_keys(o, [(1, True), (A.F(tsand + 0.3), False), (A.F(tline + 0.2), True)])
A.loc(hatch, tsand + 0.05, (XB + 0.1, -0.505, 1.18)); A.loc(hatch, tsand + 0.3, (XB + 0.22, -0.52, 1.18))
A.scl(pile, tsand + 0.3, (0.001, 0.001, 0.001)); A.scl(pile, tline + 0.3, (1, 1, 1))
dz = 0.14
for o in (sandtop, plate):
    z0 = o.location.z; A.loc(o, tsand + 0.3, (XB, 0, z0)); A.loc(o, tline, (XB, 0, z0 - dz)); A.loc(o, tline + 0.12, (XB, 0, z0 - dz - 0.008)); A.loc(o, tline + 0.25, (XB, 0, z0 - dz))
p0 = Vector(gb.location); A.loc(gb, tsand + 0.3, tuple(p0)); A.loc(gb, tline, (p0.x, p0.y, p0.z - dz)); A.loc(gb, tline + 0.12, (p0.x, p0.y, p0.z - dz - 0.008)); A.loc(gb, tline + 0.25, (p0.x, p0.y, p0.z - dz))
dust('dB', (XB + 0.1, -0.75, 1.15), tsand + 0.5, n=8, r=0.4, s=0.5)
WS = worker('ws', (XB + 0.95, -1.0, 0.0), JACK_BROWN, TROUS2, s=1.0, heading=R(40))
WS['root'].location.z = 1.1 - 0.0
A.loc(WS['root'], tL, (XB + 0.95, -1.0, 0.05))
rbox('b_step', (1.2, 0.8, 0.1), TIMBER2, (XB + 0.95, -1.0, 0.0), bevel=0.01)
pose(WS, tsand - 0.3, sh_R=(-60, -20, 0), el_R=(-40, 0, 0), torso=(20, 0, 15), head=(25, 0, 20))
pose(WS, tsand + 0.3, sh_R=(-55, -40, 0), el_R=(-20, 0, 0), torso=(16, 0, 18), head=(30, 0, 25))     # pulls the hatch
pose(WS, tlower, sh_R=(-20, -15, 0), el_R=(-30, 0, 0), torso=(6, 0, 10), head=(-10, 0, 10))         # watches the beam
pose(WS, tline + 0.15, head=(-4, 0, 0), sh_L=(-70, 20, 0), el_L=(-90, 0, 0))                         # thumbs up gesture
life(WS, tsand, tjacks)
bl = bpy.data.lights.new('b_key', 'AREA'); bl.energy = 420; bl.size = 3; bl.color = hexrgb('#FFD3A0')[:3]
blo = _link(bpy.data.objects.new('b_key', bl)); blo.location = (XB + 2.5, -3.5, 3.8); blo.rotation_euler = (R(50), 0, R(35))
C.pose(tsand - 0.08, (XB - 1.3, -2.5, 2.0), (XB + 0.1, -0.3, 1.35), cut=True); focus(tsand - 0.08, 3.1, 2.6); lens(tsand - 0.08, 30)
C.pose(tjacks - 0.3, (XB - 0.9, -2.2, 1.75), (XB + 0.1, -0.3, 1.32))
# hydraulic jack at the foot of a leg (1:1): a worker pumps, the shoe rises a few centimetres
XJ = 700.0
rbox('j_bg', (40, 0.3, 20), SKYM, (XJ, 9, 6), bevel=0.0)
rbox('j_ground', (40, 30, 0.1), DIRT, (XJ, 0, -0.05), bevel=0.0)
rbox('j_stone', (2.2, 2.2, 0.6), STONE, (XJ, 0.4, 0.3), bevel=0.04)
jc = cyl('j_cyl', 0.22, 0.45, STEEL, (XJ, 0.4, 0.82), seg=24)
pst = cyl('j_piston', 0.15, 0.3, mat('chrome', '#D7DEE6', rough=0.08, metal=1.0), (XJ, 0.4, 1.12), seg=24)
shoe = empty('j_shoe', (XJ, 0.4, 1.28))
rbox('j_shoeb', (1.4, 1.4, 0.16), IRON, (0, 0, 0.0), bevel=0.02, parent=shoe)
for i, (dx, dy) in enumerate(((-0.55, -0.55), (0.55, -0.55), (0.55, 0.55), (-0.55, 0.55))):
    beam(f'j_ch{i}', (dx, dy, 0.08), (dx + 1.6, dy + 1.2, 6.0), 0.16, parent=shoe)
for k in range(6):
    beam(f'j_br{k}', (-0.55 + 0.27 * k, -0.55 + 0.2 * k, 0.1 + k), (0.55 + 0.27 * (k + 1), -0.55 + 0.2 * (k + 1), 1.1 + k), 0.07, parent=shoe)
lever = empty('j_lever', (XJ + 0.3, 0.1, 0.72))
beam('j_lv', (0, 0, 0), (0.9, -0.3, 0.25), 0.04, parent=lever)
WJ = worker('wj', (XJ + 1.35, -0.55, 0), JACK_BLUE, TROUS, s=1.0, heading=R(50))
t = tjacks - 0.15; k = 0
while t < tcranes:
    up = k % 2 == 0
    A.rot(lever, t, (0, R(-14 if up else 10), 0))
    pose(WJ, t, sh_R=(-65 if up else -40, -15, 0), el_R=(-30 if up else -50, 0, 0), sh_L=(-60 if up else -38, 15, 0), el_L=(-30 if up else -50, 0, 0),
         torso=(8 if up else 22, 0, 0), head=(4, 0, -10))
    t += 0.38; k += 1
for o, z0 in ((shoe, 1.28), (pst, 1.12)):
    A.loc(o, tjacks - 0.15, (XJ, 0.4, z0)); A.loc(o, tfixed + 0.6, (XJ, 0.4, z0 + 0.06)); A.loc(o, tcranes - 0.2, (XJ, 0.4, z0 + 0.065))
life(WJ, tjacks - 0.2, tcranes)
jl = bpy.data.lights.new('j_key', 'AREA'); jl.energy = 420; jl.size = 3; jl.color = hexrgb('#FFD3A0')[:3]
jlo = _link(bpy.data.objects.new('j_key', jl)); jlo.location = (XJ + 3, -3.5, 3.8); jlo.rotation_euler = (R(50), 0, R(40))
C.pose(tjacks - 0.2, (XJ - 0.7, -2.7, 0.8), (XJ + 0.6, 0.1, 1.0), cut=True); focus(tjacks - 0.2, 2.6, 2.6); lens(tjacks - 0.2, 26)
C.pose(tcranes - 0.25, (XJ - 0.35, -2.45, 0.85), (XJ + 0.6, 0.1, 1.05))
# cranes climb as it grows: camera tilts up along the tower
C.pose(tcranes - 0.2, (9.5, -9.5, 1.2), (0, 0, 7.0), cut=True); focus(tcranes - 0.2, 14, 5.6); lens(tcranes - 0.2, 22)
C.pose(tRe - 0.05, (8.8, -9.0, 4.2), (0, 0, 12.5))


# ================================================================ REVEAL (time-lapse to the top, then a slow orbit; the name in 2D)
C.pose(tRe, (3.5, -15.0, 1.0), (0, 0, 8.0), cut=True); focus(tRe, 16, 5.6); lens(tRe, 22)
C.pose(tRe + 2.6, (5.0, -26.0, 4.5), (0, 0, 16.0))
for i in range(8):                                                     # slow orbit to the end of the scene
    a = R(-79) + R(14) * i / 7
    tt = tRe + 2.6 + (END('reveal') - tRe - 2.65) * (i + 1) / 8
    C.pose(tt, (40 * math.cos(a) * 0.68, 40 * math.sin(a) * 0.68, 4.5 + 1.2 * i / 7), (0, 0, 14.5))


# ================================================================ ENDING (a worker looks up at the stairs, then waves)
WE = worker('we', (1.05, -9.8, 0), JACK_BLUE, s=0.1, heading=R(-10))
for o in [WE['root']] + list(WE['root'].children_recursive):
    hide_keys(o, [(1, True), (A.F(tE), False)])
pose(WE, tE, sh_R=(-150, -10, 0), el_R=(-10, 0, 0), sh_L=(0, 8, 0), head=(-30, 0, 15), torso=(-6, 0, 0))   # points up
tcomment = T('ending', 'comment'); tfollow = T('ending', 'follow')
pose(WE, tcomment - 0.2, head=(-2, 0, -20), torso=(0, 0, -10), sh_R=(-10, -10, 0), el_R=(-20, 0, 0))   # turns to us
pose(WE, tcomment + 0.25, sh_R=(-10, -150, 0), el_R=(0, -20, 0), head=(2, 0, -24))
t = tcomment + 0.35; k = 0
while t < DUR:
    A.rot(WE['el_R'], t, (0, R(-45 if k % 2 else -5), 0)); t += 0.28; k += 1
A.scl(WE['mouth'], tcomment, (1, 1, 1)); A.scl(WE['mouth'], tcomment + 0.3, (1.4, 1, 0.6))
life(WE, tE, DUR)
C.pose(tE, (1.25, -10.6, 0.12), (0.3, -2.0, 6.0), cut=True); focus(tE, 1.0, 2.2); lens(tE, 20)
C.pose(DUR, (1.35, -10.85, 0.16), (0.3, -2.0, 6.6))


for o_ in (TW_, KW_, O['r_back'], O['b_bg'], O['j_bg'], O['w_bg']):
    o_.visible_shadow = False
# ---------------------------------------------------------------- finish: eased curves everywhere, gentle handheld camera
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in A.fcurves(o):
            for kp in fc.keyframe_points:
                if kp.interpolation == 'BEZIER':
                    kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
C.handheld(strength=0.003, scale=42.0, loc_strength=0.006)
# lens / focus / f-stop change only at cuts (stepped), never drift toward the next shot's value
# new keys inherit the previous key's interpolation in Blender 5, so after the first cut every camera key became CONSTANT.
# Re-ease every camera key except the hold frames just before each cut.
HOLDS = {A.F(t) - 1 for t in CUTS}
for fc in A.fcurves(cam):
    if fc.data_path in ('location', 'rotation_euler'):
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) in HOLDS:
                kp.interpolation = 'CONSTANT'
            else:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
        for kp in fc.keyframe_points:                    # first key of each shot: flat handles = a true ease-in
            if int(round(kp.co[0])) - 1 in HOLDS or int(round(kp.co[0])) == 1:
                kp.handle_left_type = 'FREE'; kp.handle_right_type = 'FREE'
                kp.handle_left = (kp.co[0] - 4, kp.co[1]); kp.handle_right = (kp.co[0] + 4, kp.co[1])
for fc in A.fcurves(cam.data):
    if fc.data_path in ('lens', 'dof.focus_distance', 'dof.aperture_fstop'):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'

args = sys.argv
if '--cuts' in args:
    json.dump(sorted(CUTS), open(os.path.join(HERE, 'build/cuts.json'), 'w'))
if '--stills' in args:
    ts = [float(v) for v in args[args.index('--stills') + 1].split(',')]
    os.makedirs(os.path.join(HERE, 'out3d/stills'), exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(A.F(t))
        bpy.context.scene.render.filepath = os.path.join(HERE, f'out3d/stills/t{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--render' in args:
    st_ = int(args[args.index('--step') + 1]) if '--step' in args else 1
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe = int(args[args.index('--to') + 1]) if '--to' in args else None
    od = os.environ.get('OUTDIR', os.path.join(HERE, 'out3d/frames'))
    render_frames(od, fs, fe, st_)
