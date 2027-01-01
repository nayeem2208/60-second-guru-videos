"""Blender build: "Split equally" - what if everything on Earth were split equally between 8 billion people?
(made 1 Jan 2027 for Sat 2 Jan 2027, 7:30 pm IST; Proven-topic bank B7, scale what-if, fun-first explainer).
Motion v2: every frame at 24 fps, eased Bezier keys, anticipation / arcs / overshoot / squash, idle life on every
character (breathing, blinking, head turns, tail swish, chewing), staggered timing, eased handheld camera.
NO TEXT in the 3D: every word and number is in scenes.js.
Zones along X: hook globe 0, nugget close-up 150, land 300, snow edge 450, cow 600, herd 750, vault 900, ring 1000, ending 1200."""
import sys, json, math, os, random
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy, bmesh
from mathutils import Vector, Euler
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
random.seed(7)
O = bpy.data.objects


def T(scene, word=None, nth=0):
    s = SC[scene]
    if word is None:
        return s['start']
    hits = [w for w in s['words'] if w['text'].lower().strip('.,?!:') == word.lower()]
    return s['start'] + hits[nth]['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


# ================================================================ world: golden-hour sky, warm sun, cool fill
world = sc.world; nt = world.node_tree; bg = nt.nodes['Background']
try:
    sky = nt.nodes.new('ShaderNodeTexSky')
    for st in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try:
            sky.sky_type = st; break
        except Exception:
            pass
    sky.sun_elevation = R(12); sky.sun_rotation = R(200)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.22
except Exception as e:
    print('sky fallback', e); bg.inputs['Color'].default_value = hexrgb('#F2C79B'); bg.inputs['Strength'].default_value = 0.7
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 3.0; sund.angle = R(2.0); sund.color = hexrgb('#FFD9B0')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (R(74), 0, R(30))
fd = bpy.data.lights.new('fill', 'SUN'); fd.energy = 0.5; fd.color = hexrgb('#9DBEFF')[:3]
fill = _link(bpy.data.objects.new('fill', fd)); fill.rotation_euler = (R(40), 0, R(-150))


# ================================================================ materials (procedural texture on everything)
def nmat(name, c0, c1, scale=6.0, rough=0.6, metal=0.0, bump=0.15, detail=6, coat=0.0, emit=0.0, obj=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    tco = g.nodes.new('ShaderNodeTexCoord') if obj else None
    if obj:
        g.links.new(tco.outputs['Object'], n.inputs['Vector'])
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    try:
        p.inputs['Coat Weight'].default_value = coat
    except KeyError:
        pass
    if emit:
        g.links.new(r.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    if bump:
        n2 = g.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 10
        if obj:
            g.links.new(tco.outputs['Object'], n2.inputs['Vector'])
        b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        g.links.new(n2.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
        mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.7; mr.inputs['To Max'].default_value = min(1, rough * 1.4)
        g.links.new(n2.outputs['Fac'], mr.inputs['Value']); g.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


def wood(name, c0, c1, scale=5.0, rough=0.65, dist=9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    w = g.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = dist
    w.inputs['Detail'].default_value = 4
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(w.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.3
    g.links.new(w.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough
    return m


def patches(name, c0, c1, scale=1.6, lo=0.46, hi=0.5, rough=0.7, bump=0.08, coord_obj=None):
    """Two-colour patches (cow hide) from a noise mask, with a fine hair bump."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    tc = g.nodes.new('ShaderNodeTexCoord')
    if coord_obj:
        tc.object = coord_obj
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3
    g.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = g.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = lo; r.color_ramp.elements[0].color = hexrgb(c0)
    r.color_ramp.elements[1].position = hi; r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac'])
    n3 = g.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 9
    mix = g.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = 0.04
    g.links.new(r.outputs['Color'], mix.inputs[6]); g.links.new(n3.outputs['Color'], mix.inputs[7])
    g.links.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    n2 = g.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 160; n2.inputs['Detail'].default_value = 8
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
    g.links.new(n2.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


GRASS = nmat('grass', '#34591C', '#7A9434', scale=0.08, rough=0.85, bump=0.35, obj=True)
GRASS2 = nmat('grass2', '#2F5A1C', '#5E8A2C', scale=9, rough=0.8, bump=0.2)
DIRT = nmat('dirt', '#5E4A34', '#85705A', scale=0.5, rough=0.9, bump=0.35, obj=True)
SNOW = nmat('snow', '#AFC0D6', '#DCE6F2', scale=0.4, rough=0.5, bump=0.3, coat=0.2, obj=True)
ICE = nmat('ice', '#8FC3E8', '#D8F0FF', scale=4, rough=0.08, bump=0.08, coat=1.0)
TABLEW = wood('tablew', '#4A2C17', '#7E4F2B', 6, dist=5)
BOARD = wood('board', '#8E5E32', '#B8844E', 9, rough=0.55, dist=4)
FENCE = wood('fence', '#6B4C30', '#9A744C', 9, rough=0.8)
PLASTER = nmat('plaster', '#5A4434', '#76604E', 1.2, 0.9, bump=0.3, obj=True)
CONCRETE = nmat('concrete', '#4A4D52', '#6A6E75', 1.0, 0.85, bump=0.4, obj=True)
FLOORV = nmat('floorv', '#121418', '#22252B', 1.5, 0.12, bump=0.05, coat=0.8, obj=True)   # polished vault floor (planar reflection)
STEEL = nmat('steel', '#6F7378', '#B3B8BE', scale=30, rough=0.22, metal=0.95, bump=0.05)
DSTEEL = nmat('dsteel', '#3B3F45', '#5E646C', scale=20, rough=0.35, metal=0.9, bump=0.08)
GOLD = nmat('gold', '#B07A1E', '#E2B24A', scale=18, rough=0.18, metal=1.0, bump=0.03)
GOLDR = nmat('goldr', '#C58A22', '#F0C15A', scale=30, rough=0.1, metal=1.0, bump=0.02, emit=0.15)
VELVET = nmat('velvet', '#5A0E18', '#8A1A28', scale=40, rough=0.95, bump=0.3)
BARK = nmat('bark', '#3E2A1C', '#5E4330', 12, 0.9, bump=0.4)
LEAF = nmat('leaf', '#2E5520', '#6B8F30', scale=5, rough=0.7, bump=0.2)
WHITEP = nmat('whitep', '#E6E6E0', '#FFFFFF', 20, 0.6, bump=0.05)      # pitch line paint
SKIN = nmat('skin', '#B97E5A', '#D39A74', scale=5, rough=0.55, bump=0.02)
HAIR = nmat('hair', '#15100C', '#2C2018', scale=40, rough=0.45, bump=0.2)
WHITE = mat('white', '#F2EEE6', rough=0.5)
BLACK = mat('black', '#0E0E12', rough=0.3, coat=0.6)
HOOD_BLUE = nmat('hblue', '#1B48B8', '#2A62D8', scale=9, rough=0.8, bump=0.25)   # brand royal blue hoodie (our guy)
JEANS = nmat('jeans', '#1E2A44', '#34466A', scale=14, rough=0.85, bump=0.3)
JK = [nmat('jk0', '#A8321E', '#C9482E', 9, 0.8, bump=0.25), nmat('jk1', '#2E6B4A', '#3E8A60', 9, 0.8, bump=0.25),
      nmat('jk2', '#C98A1E', '#E2A73A', 9, 0.8, bump=0.25), nmat('jk3', '#5A3A78', '#74509A', 9, 0.8, bump=0.25)]
TROUS = [nmat('tr0', '#3A3430', '#554C44', 9, 0.85, bump=0.25), nmat('tr1', '#6E6250', '#8F8068', 9, 0.85, bump=0.25)]
SKINS = [nmat('sk1', '#8A5A3C', '#A46E4C', 5, 0.55, bump=0.02), nmat('sk2', '#E0B092', '#F0C4A8', 5, 0.55, bump=0.02),
         nmat('sk3', '#6A4430', '#82553C', 5, 0.55, bump=0.02), nmat('sk4', '#C9956E', '#DDAA84', 5, 0.55, bump=0.02)]
PUFFER = nmat('puffer', '#B83A04', '#D04E0A', scale=12, rough=0.35, bump=0.35, coat=0.4)   # the big orange coat
PINK = nmat('pink', '#C87E78', '#E3A098', 6, 0.5, bump=0.05)
HORN = nmat('horn', '#CDBB9A', '#EADCC0', 10, 0.4, bump=0.05)
HOOF = nmat('hoof', '#1E1814', '#3A2E24', 10, 0.4, bump=0.05)
LEATHER = nmat('leather', '#6E1E18', '#92302A', 10, 0.5, bump=0.1)
GLASS = mat('glass', '#DDEEFF', rough=0.02); GLASS.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
GLOWW = mat('glowW', '#FFE6C0', emit=3.0)
FLAGR = nmat('flagr', '#5A0604', '#780A06', 8, 0.7, bump=0.1)

# ----------------------------------------------------------------------------- helpers


def cone(name, r1, r2, d, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=24):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=d, vertices=seg)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return _finish(o, m)


def torus(name, Rr, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=40, mseg=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=Rr, minor_radius=r, major_segments=seg, minor_segments=mseg)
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
        for md in list(o.modifiers):
            pass
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def inst(src, name, loc, rz=0.0, s=1.0, parent=None, rot=None):
    o = _link(bpy.data.objects.new(name, src.data)); o.location = loc
    o.rotation_euler = rot if rot else (0, 0, rz)
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    if parent: o.parent = parent
    return o


def hide_keys(o, states):
    for fr, h in states:
        o.hide_render = h; o.keyframe_insert('hide_render', frame=fr)
        o.hide_viewport = h; o.keyframe_insert('hide_viewport', frame=fr)


def show_between(root, t0, t1):
    """Visible only in [t0, t1) for root and all children (handles t0 == 0)."""
    for o in [root] + list(root.children_recursive):
        st = []
        if A.F(t0) > 1:
            st += [(1, True), (A.F(t0), False)]
        else:
            st += [(1, False)]
        if t1 is not None and t1 < DUR:
            st += [(A.F(t1), True)]
        hide_keys(o, st)


def lumpy(name, r, m, loc, parent=None, amt=0.25, seg=24, scale=(1, 1, 1)):
    o = sphere(name, r, m, loc, scale=scale, parent=parent, seg=seg)
    tx = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tx.noise_scale = r * 0.9
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tx; d.strength = r * amt; d.mid_level = 0.5
    return o


cam = camera(lens=30)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
cam.data.clip_start = 0.02; cam.data.clip_end = 1500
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


def area(name, loc, rot, energy, size, color):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = hexrgb(color)[:3]
    o = _link(bpy.data.objects.new(name, ld)); o.location = loc; o.rotation_euler = rot
    return o


def spot(name, loc, rot, energy, angle, color, blend=0.4, size=0.3):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy; ld.spot_size = R(angle); ld.spot_blend = blend
    ld.shadow_soft_size = size; ld.color = hexrgb(color)[:3]
    o = _link(bpy.data.objects.new(name, ld)); o.location = loc; o.rotation_euler = rot
    return o


def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ================================================================ the person (rigged, stylized, modern clothes)
def person(name, loc, top=HOOD_BLUE, trous=JEANS, skin=SKIN, s=1.0, heading=0.0, hood=True, hair=True, beard=False):
    """Standing person ~1.8 m. Pivots: root, torso, head, eyes, brows, mouth, sh_L/sh_R, el_L/el_R, hip_L/hip_R, grip_L/R.
    Arms hang along -Z: side raise = shoulder Y (left +, right -), forward = negative X; elbow bend = negative X."""
    root = empty(name, loc); root.scale = (s, s, s); root.rotation_euler = (0, 0, heading)
    rig = {'root': root}
    for side, sx in (('L', -1), ('R', 1)):
        hp = empty(f'{name}_hip{side}', (sx * 0.12, 0, 0.95), parent=root)
        limb(f'{name}_thigh{side}', (0, 0, 0), (0, 0, -0.46), 0.085, trous, parent=hp)
        limb(f'{name}_shin{side}', (0, 0, -0.46), (0, 0.0, -0.84), 0.075, trous, parent=hp)
        rbox(f'{name}_shoe{side}', (0.15, 0.29, 0.11), WHITE, (0, -0.06, -0.89), bevel=0.05, parent=hp)
        rbox(f'{name}_sole{side}', (0.16, 0.3, 0.03), BLACK, (0, -0.06, -0.94), bevel=0.012, parent=hp)
        rig[f'hip_{side}'] = hp
    torso = empty(f'{name}_torso', (0, 0, 0.95), parent=root); rig['torso'] = torso
    sphere(f'{name}_body', 0.3, top, (0, 0, 0.3), scale=(1.0, 0.72, 1.25), parent=torso, seg=32)
    sphere(f'{name}_pelvis', 0.22, trous, (0, 0, 0.02), scale=(1.15, 0.85, 0.6), parent=torso, seg=20)
    if hood:
        torus(f'{name}_hood', 0.17, 0.06, top, (0, 0.03, 0.6), rot=(R(12), 0, 0), parent=torso, seg=24)
        rbox(f'{name}_pocket', (0.3, 0.03, 0.13), top, (0, -0.215, 0.12), bevel=0.02, parent=torso)
        for sx in (-1, 1):
            cyl(f'{name}_str{sx}', 0.008, 0.16, WHITE, (sx * 0.05, -0.2, 0.5), parent=torso, seg=6, bevel=0)
    head = empty(f'{name}_head', (0, 0, 0.66), parent=torso); rig['head'] = head
    cyl(f'{name}_neck', 0.07, 0.14, skin, (0, 0, 0.04), parent=head, seg=16)
    sphere(f'{name}_skull', 0.17, skin, (0, -0.01, 0.24), scale=(0.95, 0.98, 1.1), parent=head, seg=32)
    sphere(f'{name}_nose', 0.035, skin, (0, -0.175, 0.23), scale=(0.8, 1.0, 1.1), parent=head, seg=12)
    for sx in (-1, 1):
        sphere(f'{name}_ear{sx}', 0.04, skin, (sx * 0.165, 0, 0.23), scale=(0.5, 0.8, 1.1), parent=head, seg=10)
    if beard:
        sphere(f'{name}_beard', 0.13, HAIR, (0, -0.06, 0.15), scale=(1.15, 0.9, 0.75), parent=head, seg=16)
    eyes = empty(f'{name}_eyes', (0, -0.15, 0.27), parent=head); rig['eyes'] = eyes
    brows = empty(f'{name}_brows', (0, -0.155, 0.325), parent=head); rig['brows'] = brows
    for sx in (-1, 1):
        sphere(f'{name}_ew{sx}', 0.032, WHITE, (sx * 0.06, 0, 0), scale=(1, 0.5, 1.15), parent=eyes, seg=12)
        sphere(f'{name}_ep{sx}', 0.019, BLACK, (sx * 0.062, -0.013, 0), scale=(1, 0.5, 1.15), parent=eyes, seg=10)
        rbox(f'{name}_brow{sx}', (0.06, 0.02, 0.016), HAIR, (sx * 0.06, 0, 0), rot=(0, R(-10 * sx), 0), bevel=0.006, parent=brows)
    mouth = empty(f'{name}_mouth', (0, -0.15, 0.135), parent=head); rig['mouth'] = mouth
    sphere(f'{name}_mouthM', 0.035, mat('mouthm', '#4A1A1A', 0.5), (0, 0, 0), scale=(1.2, 0.4, 0.6), parent=mouth, seg=12)
    if hair:
        lumpy(f'{name}_hair', 0.175, HAIR, (0, 0.02, 0.3), parent=head, amt=0.35, seg=20, scale=(1.0, 1.02, 0.72))
    for side, sx in (('L', -1), ('R', 1)):
        sh = empty(f'{name}_sh{side}', (sx * 0.29, 0, 0.55), parent=torso)
        limb(f'{name}_ua{side}', (0, 0, 0), (0, 0, -0.3), 0.078, top, parent=sh)
        el = empty(f'{name}_el{side}', (0, 0, -0.3), parent=sh)
        limb(f'{name}_fa{side}', (0, 0, 0), (0, 0, -0.27), 0.068, top, parent=el)
        sphere(f'{name}_hand{side}', 0.058, skin, (0, 0, -0.33), scale=(0.85, 0.75, 1.0), parent=el, seg=14)
        hand = empty(f'{name}_grip{side}', (0, -0.02, -0.34), parent=el)
        rig[f'sh_{side}'] = sh; rig[f'el_{side}'] = el; rig[f'grip_{side}'] = hand
    return rig


def pose(rig, t, **kw):
    for k, v in kw.items():
        A.rot(rig[k], t, (R(v[0]), R(v[1]), R(v[2])))


REST = dict(sh_L=(0, 8, 0), el_L=(-12, 0, 0), sh_R=(0, -8, 0), el_R=(-12, 0, 0), torso=(0, 0, 0), head=(0, 0, 0))


def life(rig, t0, t1, look=None):
    A.breathe(rig['torso'], t0, t1, period=random.uniform(1.4, 1.9), amt=0.018)
    A.blink(rig['eyes'], t0, t1, every=random.uniform(2.0, 2.8))
    for tt, (hx, hz) in (look or []):
        A.rot(rig['head'], tt, (R(hx), 0, R(hz)))


def wave(rig, t0, t1, side='R'):
    sgn = -1 if side == 'R' else 1
    pose(rig, t0, **{f'sh_{side}': (-10, 150 * sgn, 0), f'el_{side}': (0, 20 * sgn, 0)})
    t = t0 + 0.2; k = 0
    while t < t1:
        A.rot(rig[f'el_{side}'], t, (0, R((45 if k % 2 else 5) * sgn), 0)); t += 0.28; k += 1


# ----------------------------------------------------------------------------- scenery pieces (instanced)
def grass_tuft_src():
    parts = []
    for k in range(7):
        a = k * 2 * math.pi / 7 + random.uniform(-0.3, 0.3)
        o = cone(f'_gb{k}', 0.018, 0.0, random.uniform(0.18, 0.32), GRASS2, (0.03 * math.cos(a), 0.03 * math.sin(a), 0.1),
                 rot=(R(random.uniform(8, 22)) * math.cos(a + 1.57), R(random.uniform(8, 22)) * math.sin(a + 1.57), 0), seg=4)
        parts.append(o)
    g = joined('TUFT', parts); g.location = (-999, -999, -60)
    return g


def tree_src():
    parts = [cyl('_tt', 0.18, 3.2, BARK, (0, 0, 1.6), seg=10, bevel=0)]
    for k, (x, y, z, r) in enumerate(((0, 0, 3.6, 1.5), (0.8, 0.3, 3.1, 1.1), (-0.7, -0.4, 3.2, 1.15), (0.1, 0.5, 4.5, 1.0))):
        parts.append(lumpy(f'_tl{k}', r, LEAF, (x, y, z), amt=0.35, seg=16))
    t = joined('TREE', parts); t.location = (-999, -999, -60)
    return t


TUFT = grass_tuft_src()
TREE = tree_src()


def grass_field(tag, cx, cy, w, d, n, zone_r=None):
    for i in range(n):
        x = cx + random.uniform(-w / 2, w / 2); y = cy + random.uniform(-d / 2, d / 2)
        inst(TUFT, f'{tag}{i}', (x, y, 0), random.uniform(0, 6.28), random.uniform(0.7, 1.4))


def trees(tag, cx, cy, rad0, rad1, n, arc=(0, 2 * math.pi)):
    for i in range(n):
        a = random.uniform(*arc); rr = random.uniform(rad0, rad1)
        inst(TREE, f'{tag}{i}', (cx + rr * math.cos(a), cy + rr * math.sin(a), 0), random.uniform(0, 6.28), random.uniform(0.8, 1.5))


hazeM = bpy.data.materials.new('haze'); hazeM.use_nodes = True
_hg = hazeM.node_tree; _hp = _hg.nodes['Principled BSDF']
_hp.inputs['Base Color'].default_value = hexrgb('#F5D2A8'); _hp.inputs['Emission Color'].default_value = hexrgb('#F5D2A8')
_hp.inputs['Emission Strength'].default_value = 0.35; _hp.inputs['Roughness'].default_value = 1.0
_htc = _hg.nodes.new('ShaderNodeTexCoord'); _hsep = _hg.nodes.new('ShaderNodeSeparateXYZ')
_hg.links.new(_htc.outputs['Generated'], _hsep.inputs['Vector'])
_hmr = _hg.nodes.new('ShaderNodeMapRange'); _hmr.inputs['From Min'].default_value = 0.0; _hmr.inputs['From Max'].default_value = 1.0
_hmr.inputs['To Min'].default_value = 0.2; _hmr.inputs['To Max'].default_value = 0.0
_hg.links.new(_hsep.outputs['Y'], _hmr.inputs['Value']); _hg.links.new(_hmr.outputs['Result'], _hp.inputs['Alpha'])


def haze_cards(tag, cx, cy, dys=(30, 45, 65, 95), w=260, h=40, rz=0.0):
    for k, dy in enumerate(dys):
        bpy.ops.mesh.primitive_plane_add(size=1)
        o = bpy.context.active_object; o.name = f'{tag}{k}'
        o.scale = (w, h, 1); o.rotation_euler = (R(90), 0, rz)
        o.location = (cx - dy * math.sin(rz), cy + dy * math.cos(rz), h / 2 - 2)
        o.data.materials.append(hazeM); o.visible_shadow = False


DUSTM = mat('dust', '#D8BE98', rough=1.0)
DUSTM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35
PUFF = sphere('PUFF', 0.5, DUSTM, (-999, -999, -60), seg=10)


def dust(tag, c, t, n=10, r=0.6, s=1.0):
    for i in range(n):
        o = inst(PUFF, f'{tag}{i}', c, 0, 0.001)
        a = random.uniform(0, 6.28); rr = random.uniform(0.3, 1.0) * r
        visible(o, t, t + 1.2)
        A.loc(o, t, c); A.scl(o, t, 0.05 * s)
        A.loc(o, t + 1.1, (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + random.uniform(0.1, 0.5) * r))
        A.scl(o, t + 0.5, 0.35 * s * random.uniform(0.7, 1.2)); A.scl(o, t + 1.15, 0.001)


CHUNKM = nmat('chunk', '#4E3A2A', '#7A5E44', 8, 0.9, bump=0.3)
CHUNK = lumpy('CHUNK', 0.05, CHUNKM, (-999, -999, -60), amt=0.5, seg=10)


def crumbs(tag, c, t, n=12, r=0.8):
    for i in range(n):
        o = inst(CHUNK, f'{tag}{i}', c, 0, random.uniform(0.4, 1.0))
        visible(o, t)
        a = random.uniform(0, 6.28); rr = random.uniform(0.35, 1.0) * r
        p1 = (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), 0.055)
        A.fly_arc(o, t, t + random.uniform(0.3, 0.5), c, p1, lift=random.uniform(0.2, 0.6), spin=(R(300), R(200), 0))


# ================================================================ EARTH: 16 orange-segment "lunes" with a glowing layered inside
EC = empty('EARTH_C', (0, 0, 1.08))          # texture anchor for the surface + interior of every lune
ER = 1.0


def earth_surface(name, anchor):
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    tc = g.nodes.new('ShaderNodeTexCoord'); tc.object = anchor
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.25; n.inputs['Detail'].default_value = 9
    n.inputs['Roughness'].default_value = 0.6
    g.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = g.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp
    stops = [(0.0, '#08264A'), (0.5, '#124D86'), (0.535, '#2A7DB0'), (0.545, '#C9B27A'), (0.56, '#3F7A2E'),
             (0.62, '#5B8A35'), (0.68, '#8A7340'), (0.75, '#A98A5A')]
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = hexrgb(stops[0][1])
    cr.elements[1].position = stops[1][0]; cr.elements[1].color = hexrgb(stops[1][1])
    for pos, c in stops[2:]:
        e = cr.elements.new(pos); e.color = hexrgb(c)
    g.links.new(n.outputs['Fac'], r.inputs['Fac'])
    # ice caps: |z| high -> white
    sep = g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    ab = g.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; g.links.new(sep.outputs['Z'], ab.inputs[0])
    n4 = g.nodes.new('ShaderNodeTexNoise'); n4.inputs['Scale'].default_value = 4; g.links.new(tc.outputs['Object'], n4.inputs['Vector'])
    ad = g.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; g.links.new(ab.outputs[0], ad.inputs[0])
    mul = g.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.18
    g.links.new(n4.outputs['Fac'], mul.inputs[0]); g.links.new(mul.outputs[0], ad.inputs[1])
    mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.97; mr.inputs['From Max'].default_value = 1.0
    g.links.new(ad.outputs[0], mr.inputs['Value'])
    mix = g.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    g.links.new(mr.outputs['Result'], mix.inputs['Factor']); g.links.new(r.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = hexrgb('#F2F6FA')
    g.links.new(mix.outputs[2], p.inputs['Base Color'])
    # oceans glossy, land rough
    rr_ = g.nodes.new('ShaderNodeMapRange'); rr_.inputs['From Min'].default_value = 0.52; rr_.inputs['From Max'].default_value = 0.56
    rr_.inputs['To Min'].default_value = 0.12; rr_.inputs['To Max'].default_value = 0.8
    g.links.new(n.outputs['Fac'], rr_.inputs['Value']); g.links.new(rr_.outputs['Result'], p.inputs['Roughness'])
    b = g.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.25
    g.links.new(n.outputs['Fac'], b.inputs['Height']); g.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def earth_inside(name, anchor):
    """Layers from the cut face: crust, mantle, glowing outer and inner core (spherical gradient on the anchor)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    tc = g.nodes.new('ShaderNodeTexCoord'); tc.object = anchor
    gr = g.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    g.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; g.links.new(tc.outputs['Object'], n.inputs['Vector'])
    ad = g.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.04
    g.links.new(n.outputs['Fac'], ad.inputs[0]); g.links.new(gr.outputs['Fac'], ad.inputs[2])
    r = g.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'EASE'
    stops = [(0.0, '#4A3424'), (0.05, '#6B4A2E'), (0.09, '#8A2E14'), (0.45, '#C2461A'), (0.5, '#F07A14'), (0.78, '#FFC24A'), (0.82, '#FFF0B0')]
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = hexrgb(stops[0][1])
    cr.elements[1].position = stops[1][0]; cr.elements[1].color = hexrgb(stops[1][1])
    for pos, c in stops[2:]:
        e = cr.elements.new(pos); e.color = hexrgb(c)
    g.links.new(ad.outputs[0], r.inputs['Fac'])
    g.links.new(r.outputs['Color'], p.inputs['Base Color']); g.links.new(r.outputs['Color'], p.inputs['Emission Color'])
    em = g.nodes.new('ShaderNodeMapRange'); em.inputs['From Min'].default_value = 0.1; em.inputs['From Max'].default_value = 0.8
    em.inputs['To Min'].default_value = 0.0; em.inputs['To Max'].default_value = 3.0
    g.links.new(gr.outputs['Fac'], em.inputs['Value']); g.links.new(em.outputs['Result'], p.inputs['Emission Strength'])
    p.inputs['Roughness'].default_value = 0.8
    return m


def lune(name, a0, a1, r, msurf, minside, nlat=40, nlon=6, parent=None):
    """Orange-segment piece of a sphere between longitudes a0..a1 with two flat half-disc cut faces."""
    bm = bmesh.new()
    grid = []
    for i in range(nlat + 1):
        th = math.pi * i / nlat
        row = []
        for j in range(nlon + 1):
            ph = a0 + (a1 - a0) * j / nlon
            row.append(bm.verts.new((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th))))
        grid.append(row)
    # poles: merge duplicates later
    for i in range(nlat):
        for j in range(nlon):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            f.material_index = 0; f.smooth = True
    for j_edge in (0, nlon):
        vs = [grid[i][j_edge] for i in range(nlat + 1)]
        if j_edge == nlon:
            vs = vs[::-1]
        f = bm.faces.new(vs); f.material_index = 1; f.smooth = False
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(msurf); me.materials.append(minside)
    o = _link(bpy.data.objects.new(name, me))
    if parent: o.parent = parent
    return o


ESURF = earth_surface('esurf', EC); EIN = earth_inside('ein', EC)
NL = 16
LUNES = []
for i in range(NL):
    a0 = 2 * math.pi * i / NL - math.pi / 2 - math.pi / NL; a1 = a0 + 2 * math.pi / NL
    piv = empty(f'lp{i}', (0, 0, 1.08))
    L = lune(f'lune{i}', a0, a1, ER, ESURF, EIN, parent=piv)
    # lunes carry their own texture anchor child so the continents travel with the piece
    LUNES.append((piv, L, (a0 + a1) / 2))
# each lune needs its own anchor (texture must move with it): give every lune its own material copies anchored to its pivot
for piv, L, mid in LUNES:
    L.data.materials[0] = earth_surface(f'es_{L.name}', piv); L.data.materials[1] = earth_inside(f'ei_{L.name}', piv)

# the set: a dark cozy dining room, a wooden table, a big cutting board, a cleaver
HX = 0.0
rbox('h_floor', (14, 14, 0.1), wood('hfloor', '#2A1A10', '#44301E', 2), (HX, 2, -0.9), bevel=0.0)
HW = rbox('h_wall', (14, 0.2, 14), PLASTER, (HX, 4.2, 5.5), bevel=0.0)
for sx in (-1, 1):
    rbox(f'h_side{sx}', (0.2, 14, 14), PLASTER, (HX + sx * 6.5, 0, 5.5), bevel=0.0)
rbox('h_ceil', (14, 14, 0.2), PLASTER, (HX, 0, 12.5), bevel=0.0)
rbox('h_front', (14, 0.2, 14), PLASTER, (HX, -7.5, 5.5), bevel=0.0).visible_camera = False
# window glow on the back wall (warm evening), a picture frame, shelves with jars
rbox('h_win', (1.6, 0.05, 1.9), mat('hwin', '#FFB46A', emit=2.2), (HX - 2.6, 4.08, 2.6), bevel=0.0)
for k, (dx, dz, w, h) in enumerate(((0, 0, 1.75, 0.08), (0, 0, 0.08, 2.05))):
    rbox(f'h_winf{k}', (w, 0.08, h), wood('winf', '#3A2416', '#5E3B22', 4), (HX - 2.6 + dx, 4.0, 2.6 + dz), bevel=0.01)
rbox('h_frame', (1.0, 0.06, 0.75), wood('pframe', '#6E4A2A', '#A9774A', 6), (HX + 2.4, 4.05, 2.9), bevel=0.02)
rbox('h_pic', (0.82, 0.02, 0.58), nmat('pic', '#2E5A7A', '#C9A46A', 2, 0.8, bump=0), (HX + 2.4, 4.01, 2.9), bevel=0.0)
rbox('h_shelf', (2.2, 0.35, 0.06), TABLEW, (HX + 2.4, 3.9, 1.7), bevel=0.01)
for k in range(5):
    cyl(f'h_jar{k}', 0.12, 0.3 + 0.06 * (k % 2), nmat(f'jar{k}', ['#7A3A1A', '#2E5A3A', '#8A6A2A', '#3A3A6A', '#6A2A3A'][k], '#E8D8B8', 8, 0.2, bump=0.02, coat=0.8),
        (HX + 1.55 + 0.42 * k, 3.88, 1.9 + 0.03 * (k % 2)), seg=16)
# table + board
rbox('h_table', (6.6, 5.6, 0.12), TABLEW, (HX, 0.3, -0.06), bevel=0.03)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f'h_tl{sx}{sy}', 0.07, 0.86, TABLEW, (HX + sx * 3.1, 0.3 + sy * 2.6, -0.5), seg=12)
rbox('h_board', (2.9, 2.5, 0.08), BOARD, (HX, 0.05, 0.04), bevel=0.03)
# cloth napkin, salt shaker, a fork, a glass
rbox('h_napkin', (0.7, 0.5, 0.012), nmat('napkin', '#B23A2A', '#D04A36', 30, 0.9, bump=0.2), (HX - 1.9, -0.95, 0.006), rot=(0, 0, R(18)), bevel=0.005)
cyl('h_salt', 0.06, 0.2, GLASS, (HX + 1.75, -0.9, 0.1), seg=16)
cyl('h_saltcap', 0.062, 0.05, STEEL, (HX + 1.75, -0.9, 0.22), seg=16)
rbox('h_fork', (0.04, 0.55, 0.012), STEEL, (HX + 1.62, -0.35, 0.006), rot=(0, 0, R(-12)), bevel=0.004)
# giant cleaver (blade + handle + rivets)
CLV = empty('cleaver', (HX, 0, 4.0))
rbox('clv_blade', (0.05, 1.7, 1.05), STEEL, (0, -0.2, 0), bevel=0.02, parent=CLV)
rbox('clv_spine', (0.08, 1.7, 0.08), DSTEEL, (0, -0.2, 0.5), bevel=0.02, parent=CLV)
rbox('clv_handle', (0.16, 0.95, 0.22), wood('handle', '#3A2010', '#6A3E20', 12), (0, 1.15, 0.3), bevel=0.06, parent=CLV)
for k in range(3):
    cyl(f'clv_rv{k}', 0.03, 0.2, STEEL, (0, 0.85 + 0.27 * k, 0.3), rot=(0, R(90), 0), parent=CLV, seg=12, bevel=0)
# lights: warm pendant lamp over the table, a key, a cool rim, the warm window
lampP = empty('h_lamp', (HX + 0.4, 0.6, 3.5))
cone('h_shade', 0.55, 0.15, 0.4, nmat('shade', '#1E3A2A', '#2E5A3A', 6, 0.4, bump=0.05), (0, 0, 0), parent=lampP, seg=28)
sphere('h_bulb', 0.1, GLOWW, (0, 0, -0.15), parent=lampP, seg=12)
cyl('h_cord', 0.01, 2.6, BLACK, (0, 0, 1.4), parent=lampP, seg=6, bevel=0)
area('h_key', (HX - 2.2, -3.0, 3.2), (R(55), 0, R(-35)), 420, 2.5, '#FFD2A0')
area('h_pend', (HX + 0.4, 0.6, 3.2), (0, 0, 0), 260, 1.0, '#FFC98A')
area('h_rim', (HX + 2.6, 3.2, 2.6), (R(-65), 0, R(150)), 380, 2.0, '#8FB6FF')
area('h_fillb', (HX + 3.5, -3.5, 1.2), (R(75), 0, R(45)), 90, 3.0, '#9DBEFF')

# ----------------------------------------------------------------------------- HOOK timeline
t8 = T('hook', '8'); tyou = T('hook', 'you'); tgold_h = T('hook', 'gold'); tL = T('land')
tslam = 0.18
# cleaver: raised from frame 1 (anticipation: rises a touch), slams at 0.18, sinks in, then lifts away
A.loc(CLV, 0, (HX, -0.05, 2.75)); A.rot(CLV, 0, (0, 0, R(58.75)))
A.loc(CLV, 0.08, (HX, -0.05, 2.9))
A.loc(CLV, tslam, (HX, -0.05, 1.55))
A.loc(CLV, tslam + 0.12, (HX, -0.05, 1.5))
A.loc(CLV, 0.9, (HX, -0.05, 1.52)); A.loc(CLV, 1.35, (HX + 0.6, 0.6, 7.8))
# the cleaver cut along the plane facing camera; the front lune slides toward the camera (eased, with a settle)
FRONT = 1   # lune 1 is centred on -67.5 deg (toward the camera); the cleaver cuts its -56.25 deg edge
for i, (piv, L, mid) in enumerate(LUNES):
    A.loc(piv, 0, (HX, 0, 1.08)); A.rot(piv, 0, (0, 0, 0))
piv0 = LUNES[FRONT][0]
_m1 = LUNES[FRONT][2]
A.loc(piv0, tslam + 0.05, (HX, 0, 1.08)); A.loc(piv0, 0.75, (HX + 0.78 * math.cos(_m1), 0.78 * math.sin(_m1), 1.08)); A.loc(piv0, 0.95, (HX + 0.7 * math.cos(_m1), 0.7 * math.sin(_m1), 1.08))
A.rot(piv0, tslam + 0.05, (0, 0, 0)); A.rot(piv0, 0.75, (R(-4), 0, R(6))); A.rot(piv0, 0.95, (0, 0, R(4)))
# the whole globe turns slowly all the time (life) - the other lunes wobble on the slam
for i, (piv, L, mid) in enumerate(LUNES):
    if i == FRONT:
        continue
    A.rot(piv, tslam, (0, 0, 0)); A.rot(piv, tslam + 0.06, (R(random.uniform(-2, 2)), R(random.uniform(-2, 2)), 0)); A.rot(piv, tslam + 0.25, (0, 0, 0))
dust('dH', (HX, -0.9, 0.1), tslam, n=14, r=0.9, s=0.6)
crumbs('cH', (HX, -0.9, 0.1), tslam, n=12, r=0.9)
# shot H1 (0 - t8): low, close, push-in; the globe fills the lower 2/3
C.pose(0, (HX + 1.3, -4.4, 1.05), (HX, 0, 1.75)); focus(0, 4.5, 4.0); lens(0, 30)
C.pose(t8 - 0.05, (HX + 1.35, -3.6, 0.95), (HX, -0.2, 1.72))
# shot H2 (t8 - tyou): god's-eye view, all 16 pieces fan out like a flower (split 8 billion ways)
for i, (piv, L, mid) in enumerate(LUNES):
    A.loc(piv, t8 - 0.05, tuple(piv.location) if i != FRONT else (HX + 0.7 * math.cos(_m1), 0.7 * math.sin(_m1), 1.08))
    A.rot(piv, t8 - 0.05, (0, 0, R(4) if i == FRONT else 0))
    A.loc(piv, t8, (HX, 0, 1.08)); A.rot(piv, t8, (0, 0, 0))
    td = t8 + 0.1 + 0.045 * i
    A.loc(piv, td, (HX, 0, 1.08))
    out = 1.05 + 0.12 * (i % 3)
    A.loc(piv, td + 0.55, (HX + out * math.cos(mid), out * math.sin(mid), 1.08 + 0.15))
    A.loc(piv, td + 0.75, (HX + (out - 0.08) * math.cos(mid), (out - 0.08) * math.sin(mid), 1.08))
    A.rot(piv, td + 0.75, (0, 0, R(18)))
    A.rot(piv, tyou - 0.05, (0, 0, R(26)))
    for fc in A.fcurves(piv):
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) == A.F(t8 - 0.05):
                kp.interpolation = 'CONSTANT'
for o_ in [lampP, CLV] + list(lampP.children) + list(CLV.children):
    hide_keys(o_, [(1, False), (A.F(t8), True), (A.F(tyou), False)])
C.pose(t8, (HX + 0.02, -0.4, 8.4), (HX, 0.0, 0.0), cut=True); focus(t8, 7.4, 5.6); lens(t8, 30)
C.pose(tyou - 0.05, (HX + 0.02, -0.35, 10.2), (HX, 0.05, 0.0))

# ----------------------------------------------------------------------------- H3 (tyou - tL): one lone slice, a tiny gold nugget
NX = 150.0
EC2 = empty('EARTH_C2', (NX, 0, 1.08))
P2 = empty('lp_solo', (NX, 0, 1.08))
L2 = lune('lune_solo', -math.pi / 2 - math.pi / NL, -math.pi / 2 + math.pi / NL, ER, earth_surface('es2', P2), earth_inside('ei2', P2), parent=P2)
P2.rotation_euler = (0, 0, R(-52))
rbox('n_table', (6, 5, 0.12), TABLEW, (NX, 0.3, -0.06), bevel=0.03)
rbox('n_board', (3.4, 2.8, 0.08), BOARD, (NX, 0.05, 0.04), bevel=0.03)
rbox('n_wall', (14, 0.2, 7), PLASTER, (NX, 3.6, 2.5), bevel=0.0)
rbox('n_floor', (14, 14, 0.1), wood('nfloor', '#2A1A10', '#44301E', 2), (NX, 0, -0.9), bevel=0.0)
for sx in (-1, 1):
    rbox(f'n_side{sx}', (0.2, 14, 7), PLASTER, (NX + sx * 6.5, 0, 2.5), bevel=0.0)
rbox('n_ceil', (14, 14, 0.2), PLASTER, (NX, 0, 6.0), bevel=0.0)
rbox('n_front', (14, 0.2, 7), PLASTER, (NX, -7.5, 2.5), bevel=0.0).visible_camera = False
rbox('n_win', (1.6, 0.05, 1.9), mat('hwin2', '#FFB46A', emit=2.0), (NX - 1.4, 3.48, 2.0), bevel=0.0)
area('n_key', (NX - 2.0, -2.8, 2.6), (R(55), 0, R(-35)), 380, 2.0, '#FFD2A0')
area('n_rim', (NX + 2.0, 2.5, 2.2), (R(-65), 0, R(150)), 300, 2.0, '#8FB6FF')
NUGM = nmat('nugm', '#C58A22', '#F0C15A', scale=30, rough=0.15, metal=1.0, bump=0.05, emit=0.35)
spot('n_sp', (NX + 0.4, -1.6, 2.2), (0, 0, 0), 120, 25, '#FFE2B0', size=0.1); aim(O['n_sp'], (NX + 0.02, -1.15, 0.13))
NUG = lumpy('nugget', 0.08, NUGM, (NX + 0.02, -0.75, 0.6), amt=0.6, seg=16, scale=(1.2, 1.0, 0.85))
A.loc(NUG, 0, (NX + 0.15, -0.35, 0.95))
A.loc(NUG, tgold_h - 0.12, (NX + 0.15, -0.35, 0.95)); A.scl(NUG, tgold_h - 0.12, 0.001)
A.scl(NUG, tgold_h, 1.0)
A.fly_arc(NUG, tgold_h, tgold_h + 0.35, (NX + 0.15, -0.35, 0.95), (NX + 0.05, -1.0, 0.135), lift=0.15, spin=(R(360), R(120), 0))
A.loc(NUG, tgold_h + 0.5, (NX + 0.03, -1.1, 0.19)); A.loc(NUG, tgold_h + 0.65, (NX + 0.02, -1.15, 0.135))
A.loc(NUG, tgold_h + 0.75, (NX + 0.02, -1.17, 0.15)); A.loc(NUG, tgold_h + 0.85, (NX + 0.02, -1.18, 0.135))
sparkleM = mat('sparkle', '#FFE7A0', emit=7.0)
for k in range(8):
    sp = sphere(f'nsp{k}', 0.006, sparkleM, (NX, -1.18, 0.15), seg=6)
    visible(sp, tgold_h + 0.62, tgold_h + 1.3)
    a = k * 6.28 / 8
    A.loc(sp, tgold_h + 0.62, (NX + 0.02, -1.18, 0.15)); A.loc(sp, tgold_h + 1.2, (NX + 0.02 + 0.12 * math.cos(a), -1.18, 0.15 + 0.12 * math.sin(a) + 0.05))
# gentle wobble of the slice when the nugget pops out
A.rot(P2, tgold_h - 0.1, (0, 0, R(-52))); A.rot(P2, tgold_h + 0.02, (R(3), R(-2), R(-50))); A.rot(P2, tgold_h + 0.25, (0, 0, R(-52)))
C.pose(tyou, (NX + 1.5, -3.9, 0.75), (NX + 0.1, -0.4, 1.05), cut=True); focus(tyou, 3.7, 3.2); lens(tyou, 32)
C.pose(tgold_h, (NX + 1.05, -3.1, 0.55), (NX + 0.05, -0.8, 0.8)); focus(tgold_h, 2.35, 2.8)
C.pose(tL - 0.05, (NX + 0.75, -2.6, 0.42), (NX + 0.03, -1.1, 0.62))

# ================================================================ LAND (X 300): plant the flag, crane up over the plot, pitches
LX = 1000.0
tfirst = T('land', 'first'); tland = T('land', 'land'); t18 = T('land', '18,000'); tover = T('land', 'over')
tfoot = T('land', 'football'); tpitch = T('land', 'pitches'); tcatch = T('land', 'catch'); tant = T('land', 'antarctica')
tbring = T('land', 'bring'); tcoat = T('land', 'coat'); tCt = T('cattle')
rbox('l_ground', (500, 500, 0.2), GRASS, (LX, 0, -0.1), bevel=0.0)
PL = 67.5   # half side of the ~18,000 m2 plot (135 m x 135 m)
PLOTM = bpy.data.materials.new('plot'); PLOTM.use_nodes = True
_g = PLOTM.node_tree; _p = _g.nodes['Principled BSDF']
_tc = _g.nodes.new('ShaderNodeTexCoord'); _wv = _g.nodes.new('ShaderNodeTexWave'); _wv.bands_direction = 'X'
_wv.inputs['Scale'].default_value = 0.055; _wv.inputs['Distortion'].default_value = 0.0
_g.links.new(_tc.outputs['Object'], _wv.inputs['Vector'])
_cr = _g.nodes.new('ShaderNodeValToRGB'); _cr.color_ramp.interpolation = 'CONSTANT'
_cr.color_ramp.elements[0].color = hexrgb('#4E8A2A'); _cr.color_ramp.elements[1].position = 0.5; _cr.color_ramp.elements[1].color = hexrgb('#63A236')
_g.links.new(_wv.outputs['Fac'], _cr.inputs['Fac'])
_n = _g.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value = 0.3; _g.links.new(_tc.outputs['Object'], _n.inputs['Vector'])
_mx = _g.nodes.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.inputs['Factor'].default_value = 0.15
_g.links.new(_cr.outputs['Color'], _mx.inputs[6]); _g.links.new(_n.outputs['Color'], _mx.inputs[7]); _g.links.new(_mx.outputs[2], _p.inputs['Base Color'])
_p.inputs['Roughness'].default_value = 0.85
rbox('l_plot', (2 * PL, 2 * PL, 0.2), PLOTM, (LX, 0, -0.08), bevel=0.0)
POST = cyl('POST', 0.07, 1.3, FENCE, (-999, -999, -60), seg=8, bevel=0)
RAIL = rbox('RAIL', (5.0, 0.05, 0.1), FENCE, (-999, -999, -60), bevel=0.01)
k = 0
for side in range(4):
    for s_ in range(27):
        u = -PL + 5 * s_
        x, y = [(u, -PL), (PL, u), (-u, PL), (-PL, -u)][side]
        inst(POST, f'fp{k}', (LX + x, y, 0.65), 0, 1.0)
        rz = 0 if side in (0, 2) else math.pi / 2
        for hz in (0.5, 1.05):
            xo, yo = [(2.5, 0), (0, 2.5), (-2.5, 0), (0, -2.5)][side]
            inst(RAIL, f'fr{k}_{hz}', (LX + x + xo, y + yo, hz), rz, 1.0)
        k += 1
# two football pitches inside the plot (105 x 68 each), side by side; lines draw in on "football"
LINES = []


def pline(name, a, b, w=0.7):
    a = Vector(a); b = Vector(b); d = b - a
    o = rbox(name, (d.length, w, 0.03), WHITEP, ((a + b) / 2), rot=(0, 0, math.atan2(d.y, d.x)), bevel=0.0)
    LINES.append(o)
    return o


for pi_, oy in enumerate((-34.0, 34.0)):
    x0, x1 = LX - 52.5, LX + 52.5; y0, y1 = oy - 33.5, oy + 33.5
    pline(f'pl{pi_}a', (x0, y0, 0.02), (x1, y0, 0.02)); pline(f'pl{pi_}b', (x0, y1, 0.02), (x1, y1, 0.02))
    pline(f'pl{pi_}c', (x0, y0, 0.02), (x0, y1, 0.02)); pline(f'pl{pi_}d', (x1, y0, 0.02), (x1, y1, 0.02))
    pline(f'pl{pi_}h', (LX, y0, 0.02), (LX, y1, 0.02))
    torus(f'pl{pi_}cc', 9.15, 0.35, WHITEP, (LX, oy, -0.25), rot=(0, 0, 0), seg=64, mseg=6)
    for gx, sgn in ((x0, 1), (x1, -1)):
        pline(f'pl{pi_}b1{gx}', (gx, oy - 20.15, 0.02), (gx + sgn * 16.5, oy - 20.15, 0.02))
        pline(f'pl{pi_}b2{gx}', (gx, oy + 20.15, 0.02), (gx + sgn * 16.5, oy + 20.15, 0.02))
        pline(f'pl{pi_}b3{gx}', (gx + sgn * 16.5, oy - 20.15, 0.02), (gx + sgn * 16.5, oy + 20.15, 0.02))
        # goals
        for gy in (-3.66, 3.66):
            cyl(f'gp{pi_}{gx}{gy}', 0.08, 2.44, WHITE, (gx, oy + gy, 1.22), seg=10, bevel=0)
        cyl(f'gb{pi_}{gx}', 0.08, 7.32, WHITE, (gx, oy, 2.44), rot=(R(90), 0, 0), seg=10, bevel=0)
for i, o in enumerate(LINES):
    s0 = tuple(o.scale)
    A.scl(o, 0, (0.001, s0[1], s0[2])); A.scl(o, tfoot - 0.2 + 0.03 * (i % 14), (0.001, s0[1], s0[2]))
    A.scl(o, tfoot + 0.35 + 0.03 * (i % 14), s0)
for o in [x for x in O if x.name.startswith('pl') and x.name.endswith('cc')] + [x for x in O if x.name.startswith(('gp', 'gb'))]:
    A.scl(o, 0, 0.001); A.scl(o, tfoot + 0.1, 0.001); A.pop_in(o, tfoot + 0.2, 1.0, 0.4)
# grass tufts near the hero spot, trees around the plot, haze
grass_field('gtL', LX, -2.0, 14, 10, 260)
trees('trL', LX, 0, 80, 140, 60)
# the flag (red cloth on a pole) and our guy planting it
FLAGP = empty('flagp', (LX + 0.55, -0.55, 2.2))
cyl('flag_pole', 0.025, 2.2, wood('pole', '#8A6A4A', '#B8946A', 20), (0, 0, 0), parent=FLAGP, seg=10, bevel=0)
sphere('flag_knob', 0.045, GOLD, (0, 0, 1.12), parent=FLAGP, seg=12)
FLAG = empty('flag', (0, 0, 0.85), parent=FLAGP)
fl = rbox('flag_cloth', (0.75, 0.012, 0.48), FLAGR, (0.38, 0, 0), bevel=0.004, parent=FLAG)
fl.modifiers.new('wave', 'SIMPLE_DEFORM').deform_method = 'BEND'
fl.modifiers['wave'].deform_axis = 'Z'; fl.modifiers['wave'].angle = R(30)
t = 0.0; k = 0
while t < DUR:
    A.rot(FLAG, t, (0, 0, R(8 if k % 2 else -8))); t += 0.45; k += 1
P1 = person('p1', (LX, 0, 0), HOOD_BLUE, JEANS, SKIN, heading=R(20))
show_between(P1['root'], 0, tcatch)
# flag held high in the right hand, then thrust into the ground on "land" (anticipation up, slam down, squash)
A.loc(FLAGP, tL, (LX + 0.5, -0.45, 2.15)); A.loc(FLAGP, tland - 0.35, (LX + 0.5, -0.45, 2.35))
A.loc(FLAGP, tland, (LX + 0.52, -0.5, 1.05)); A.loc(FLAGP, tland + 0.1, (LX + 0.52, -0.5, 1.1))
pose(P1, tL, sh_R=(-40, -20, 0), el_R=(-60, 0, 0), sh_L=(0, 8, 0), head=(-10, 0, 20), torso=(0, 0, 0))
pose(P1, tland - 0.35, sh_R=(-150, -20, 0), el_R=(-20, 0, 0), torso=(-6, 0, 10), head=(-15, 0, 25))
pose(P1, tland, sh_R=(-55, -25, 0), el_R=(-35, 0, 0), torso=(10, 0, 10), head=(12, 0, 22))
pose(P1, tland + 0.5, sh_R=(-10, -40, 0), el_R=(-80, 0, 0), sh_L=(-10, 40, 0), el_L=(-80, 0, 0), torso=(-4, 0, 0), head=(-6, 0, -8))   # hands on hips, proud
A.loc(P1['torso'], tland - 0.35, (0, 0, 0.99)); A.loc(P1['torso'], tland, (0, 0, 0.9)); A.loc(P1['torso'], tland + 0.2, (0, 0, 0.96))
dust('dL', (LX + 0.52, -0.5, 0.05), tland, n=10, r=0.5, s=0.35)
life(P1, tL, tcatch, look=[(tland + 0.9, (-8, -20)), (t18 - 0.3, (-20, 10)), (tfoot, (-15, -30))])
A.scl(P1['mouth'], tland, (1, 1, 1)); A.scl(P1['mouth'], tland + 0.3, (1.5, 1, 0.5))   # grin
C.pose(tL, (LX + 1.6, -4.3, 0.55), (LX + 0.1, 0, 1.75), cut=True); focus(tL, 4.3, 2.4); lens(tL, 30)
C.pose(t18 - 0.05, (LX + 1.2, -3.5, 0.62), (LX + 0.15, 0, 1.6))
# shot L2: crane up to a god's-eye view of the whole plot (the guy becomes a dot)
C.pose(t18, (LX + 3, -14, 14), (LX, 0, 0.5), cut=True); focus(t18, 20, 22.0); lens(t18, 24)
C.pose(tover, (LX + 3, -30, 85), (LX, -2, 0))
C.pose(tcatch - 0.05, (LX + 1, -14, 205), (LX, 0, 0)); focus(tover, 120, 22.0)
# a football rolls in the left pitch
BALL = sphere('ball', 0.11 * 6, nmat('ballm', '#F2F2F2', '#1A1A1A', 9, 0.4, bump=0.05), (LX - 30, -34, 0.66), seg=20)
A.loc(BALL, tfoot, (LX - 30, -34, 0.66)); A.loc(BALL, tcatch, (LX + 10, -28, 0.66))
A.rot(BALL, tfoot, (0, 0, 0)); A.rot(BALL, tcatch, (R(300), R(900), 0))

# ----------------------------------------------------------------------------- snow edge (X 450): the Antarctica part of your share
SX = 1500.0
rbox('s_snow', (300, 300, 0.2), SNOW, (SX + 150, 0, -0.1), bevel=0.0)
rbox('s_grass', (300, 300, 0.2), GRASS, (SX - 150.3, 0, -0.1), bevel=0.0)
for i in range(12):   # the fence runs along the border, with snow drifted against it
    inst(POST, f'sp{i}', (SX - 0.3, -10 + 2.5 * i, 0.65), 0, 1.0)
    for hz in (0.5, 1.05):
        inst(RAIL, f'sr{i}_{hz}', (SX - 0.3, -8.75 + 2.5 * i, hz), math.pi / 2, (0.5, 1, 1))
for i in range(14):
    lumpy(f's_drift{i}', random.uniform(0.5, 1.2), SNOW, (SX + random.uniform(0.2, 14), random.uniform(-6, 30), -0.2), amt=0.4, seg=14, scale=(1.6, 1.0, 0.5))
for i in range(10):
    o = lumpy(f's_ice{i}', random.uniform(0.35, 0.9), ICE, (SX + random.uniform(2, 22), random.uniform(3, 35), 0.2), amt=0.5, seg=10)
    o.rotation_euler = (random.uniform(0, 1), random.uniform(0, 1), random.uniform(0, 6))
grass_field('gtS', SX - 4, 1, 7, 8, 120)
haze_cards('hzS', SX, 0, dys=(40, 70))
# snowflakes drifting down (instanced)
FLAKE = sphere('FLAKE', 0.02, mat('flake', '#FFFFFF', rough=0.3, emit=0.6), (-999, -999, -60), seg=6)
for i in range(120):
    x = SX + random.uniform(-2.5, 5); y = random.uniform(-3.5, 3); z0 = random.uniform(0.5, 4.5)
    f_ = inst(FLAKE, f'fl{i}', (x, y, z0), 0, random.uniform(0.6, 1.4))
    A.loc(f_, tcatch, (x, y, z0)); A.loc(f_, tCt, (x + random.uniform(-1.2, -0.3), y + random.uniform(-0.3, 0.3), z0 - random.uniform(2.0, 3.5)))
# P3: our guy (same look) shivering on the snowy side, a big orange coat drops onto him on "coat"
P3 = person('p3', (SX + 1.0, 0, 0), HOOD_BLUE, JEANS, SKIN, heading=R(-15))
show_between(P3['root'], tcatch, tCt)
pose(P3, tcatch, sh_L=(-50, 30, 0), el_L=(-100, 0, 30), sh_R=(-50, -30, 0), el_R=(-100, 0, -30), head=(8, 0, -10), torso=(6, 0, 0))   # arms crossed, hugging himself
t = tcatch + 0.1; k = 0
while t < tcoat:                          # shiver: quick small torso rolls
    A.rot(P3['torso'], t, (R(6), R(3 if k % 2 else -3), 0)); t += 0.07; k += 1
pose(P3, tant, head=(-6, 0, 35))           # looks at the penguin
pose(P3, tant + 0.5, head=(4, 0, 30))
pose(P3, tbring, head=(-30, 0, -5))        # looks up: something falling
A.scl(P3['brows'], tbring, (1, 1, 1)); A.scl(P3['brows'], tbring + 0.15, (1, 1, 1.3))
A.rot(P3['torso'], tcoat, (R(12), 0, 0)); A.rot(P3['torso'], tcoat + 0.15, (R(-4), 0, 0)); A.rot(P3['torso'], tcoat + 0.4, (0, 0, 0))
pose(P3, tcoat + 0.2, head=(-5, 0, -15), sh_L=(-40, 25, 0), el_L=(-90, 0, 25), sh_R=(-40, -25, 0), el_R=(-90, 0, -25))
life(P3, tcatch, tCt)
COAT = empty('coat', (0, 0, 2.2), parent=P3['torso'])
sphere('coat_body', 0.36, PUFFER, (0, 0, 0.3), scale=(1.05, 0.8, 1.2), parent=COAT, seg=28)
for kk in range(4):
    torus(f'coat_q{kk}', 0.345 - 0.025 * abs(kk - 1.5), 0.04, PUFFER, (0, 0, 0.06 + 0.17 * kk), parent=COAT, seg=32, mseg=8)
torus('coat_collar', 0.18, 0.08, nmat('fur', '#D9CDB8', '#F2EADA', 40, 0.9, bump=0.5), (0, 0, 0.62), parent=COAT, seg=24)
for o in [x for x in COAT.children if x.name.startswith('coat_q')]:
    o.scale = (1.05, 0.8, 1.0)
A.loc(COAT, 0, (0, 0, 2.6)); A.scl(COAT, 0, 1.0)
A.loc(COAT, tbring + 0.05, (0, -0.02, 2.6)); A.rot(COAT, tbring + 0.05, (R(20), R(-15), R(25)))
A.loc(COAT, tcoat, (0, 0, 0.0)); A.rot(COAT, tcoat, (0, 0, 0))
A.scl(COAT, tcoat, (1.12, 1.12, 0.82)); A.scl(COAT, tcoat + 0.12, (0.95, 0.95, 1.06)); A.scl(COAT, tcoat + 0.25, 1.0)
visible(COAT, tbring - 0.1)
# the penguin waddles in from the snow on "Antarctica"
PG = empty('peng', (SX + 4.5, -0.6, 0)); PGB = empty('peng_b', (0, 0, 0), parent=PG)
sphere('pg_body', 0.3, nmat('pgk', '#15171C', '#2A2E36', 20, 0.5, bump=0.1), (0, 0.02, 0.38), scale=(0.85, 0.8, 1.25), parent=PGB, seg=24)
sphere('pg_belly', 0.27, nmat('pgw', '#E8E8E4', '#FFFFFF', 20, 0.55, bump=0.08), (0, -0.07, 0.36), scale=(0.75, 0.6, 1.12), parent=PGB, seg=24)
PGH = empty('pg_head', (0, 0, 0.78), parent=PGB)
sphere('pg_headm', 0.17, nmat('pgk2', '#15171C', '#2A2E36', 20, 0.5, bump=0.1), (0, 0, 0.0), parent=PGH, seg=20)
cone('pg_beak', 0.045, 0.0, 0.14, nmat('beak', '#E07A1A', '#F29A3A', 10, 0.4, bump=0.02), (0, -0.2, -0.03), rot=(R(90), 0, 0), parent=PGH, seg=10)
PGE = empty('pg_eyes', (0, -0.13, 0.04), parent=PGH)
for sx in (-1, 1):
    sphere(f'pg_ew{sx}', 0.03, WHITE, (sx * 0.065, 0, 0), parent=PGE, seg=10)
    sphere(f'pg_ep{sx}', 0.018, BLACK, (sx * 0.068, -0.018, 0), parent=PGE, seg=8)
    sphere(f'pg_fin{sx}', 0.08, nmat('pgk3', '#15171C', '#2A2E36', 20, 0.5, bump=0.1), (sx * 0.24, 0.02, 0.42), scale=(0.3, 0.6, 1.2), parent=PGB, seg=12)
    sphere(f'pg_foot{sx}', 0.06, nmat('pgf', '#E07A1A', '#F29A3A', 10, 0.5, bump=0.02), (sx * 0.09, -0.06, 0.02), scale=(1, 1.5, 0.35), parent=PGB, seg=10)
A.loc(PG, tcatch, (SX + 4.5, -0.6, 0)); A.loc(PG, tant - 0.3, (SX + 4.5, -0.6, 0))
A.loc(PG, tant + 1.0, (SX + 2.3, -0.75, 0)); A.loc(PG, tCt, (SX + 2.1, -0.8, 0))
A.rot(PG, tcatch, (0, 0, R(70))); A.rot(PG, tant + 1.0, (0, 0, R(70))); A.rot(PG, tant + 1.4, (0, 0, R(20)))
t = tant - 0.3; k = 0
while t < tant + 1.1:                       # waddle: body rocks side to side
    A.rot(PGB, t, (0, R(10 if k % 2 else -10), 0)); t += 0.16; k += 1
A.rot(PGB, tant + 1.25, (0, 0, 0))
A.blink(PGE, tcatch, tCt, every=2.0)
A.rot(PGH, tbring, (0, 0, 0)); A.rot(PGH, tcoat + 0.1, (R(-20), 0, R(-25)))   # looks up at the falling coat too
area('s_key', (SX - 2.5, -4.0, 3.0), (R(55), 0, R(-30)), 260, 3.0, '#FFE2C0')
C.pose(tcatch, (SX + 1.9, -4.9, 1.0), (SX + 1.5, 0, 1.7), cut=True); focus(tcatch, 4.9, 3.2); lens(tcatch, 30)
C.pose(tCt - 0.05, (SX + 1.7, -3.9, 1.05), (SX + 1.45, 0, 1.6))

# ================================================================ CATTLE (X 600): a cow, the herd, five people share one cow
CX = 2000.0
tnext = T('cattle', 'next'); tcat = T('cattle', 'cattle'); t16 = T('cattle', '1.6'); tso = T('cattle', 'so')
tshare = T('cattle', 'share'); tcow = T('cattle', 'cow'); tfour = T('cattle', 'four'); tstr = T('cattle', 'strangers')
tdibs = T('cattle', 'dibs'); tfront = T('cattle', 'front'); tG = T('gold')
rbox('c_ground', (400, 400, 0.2), GRASS, (CX, 0, -0.1), bevel=0.0)
grass_field('gtC', CX, -1.5, 14, 10, 300)
trees('trC', CX, 20, 30, 90, 40, arc=(0.2, 2.9))
haze_cards('hzC', CX, 0, dys=(40, 70, 110))
# a wooden fence and a water trough behind
for i in range(10):
    inst(POST, f'cp{i}', (CX - 11 + 2.5 * i, 7.0, 0.65), 0, 1.0)
    for hz in (0.5, 1.05):
        inst(RAIL, f'cr{i}_{hz}', (CX - 9.75 + 2.5 * i, 7.0, hz), 0, (0.5, 1, 1))
rbox('c_trough', (2.4, 0.7, 0.55), FENCE, (CX + 4.0, 5.2, 0.27), bevel=0.04)
rbox('c_water', (2.2, 0.55, 0.02), nmat('cwater', '#2A4A54', '#3E6A74', 3, 0.04, bump=0.02, coat=1.0), (CX + 4.0, 5.2, 0.5), bevel=0.0)
COWM = patches('cowhide', '#F0EADF', '#0C0A08', scale=1.3, lo=0.5, hi=0.53)


def cow(name, loc, heading=0.0, rig=True):
    """Holstein-style cow (~2.3 m long), facing -Y at heading 0. Pivots: root, body, head, jaw, eyes, ears, tail."""
    root = empty(name, loc); root.rotation_euler = (0, 0, heading)
    hide = patches(f'{name}_hide', '#EDE6DA', '#0C0A08', scale=1.3, lo=0.5, hi=0.53, coord_obj=root)
    body = empty(f'{name}_bodyp', (0, 0, 1.15), parent=root)
    parts = []
    parts.append(sphere(f'{name}_body', 0.55, hide, (0, 0.05, 0), scale=(0.95, 1.9, 0.95), parent=body, seg=32))
    parts.append(sphere(f'{name}_hip', 0.5, hide, (0, 0.75, 0.08), scale=(1.0, 0.9, 1.0), parent=body, seg=24))
    parts.append(sphere(f'{name}_udder', 0.2, PINK, (0, 0.55, -0.5), scale=(1.1, 1.0, 0.7), parent=body, seg=16))
    legs = {}
    for k_, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        lp = empty(f'{name}_leg{k_}', (sx * 0.32, sy * 0.72 + 0.05, -0.25), parent=body)
        parts.append(limb(f'{name}_lu{k_}', (0, 0, 0), (0, 0, -0.55), 0.12, hide, parent=lp))
        parts.append(limb(f'{name}_ll{k_}', (0, 0, -0.55), (0, 0, -0.82), 0.085, hide, parent=lp))
        parts.append(cyl(f'{name}_hoof{k_}', 0.1, 0.12, HOOF, (0, -0.02, -0.86), parent=lp, seg=14, bevel=0.02))
        legs[k_] = lp
    head = empty(f'{name}_head', (0, -1.05, 0.25), parent=body)
    parts.append(sphere(f'{name}_neck', 0.32, hide, (0, 0.3, -0.05), scale=(0.9, 1.1, 1.0), parent=head, seg=20))
    parts.append(sphere(f'{name}_skull', 0.3, hide, (0, -0.12, 0.08), scale=(0.85, 1.1, 0.95), parent=head, seg=24))
    parts.append(sphere(f'{name}_muzzle', 0.21, PINK, (0, -0.42, -0.08), scale=(1.1, 0.85, 0.8), parent=head, seg=20))
    for sx in (-1, 1):
        parts.append(sphere(f'{name}_nos{sx}', 0.035, mat('nost', '#3A1E1E', 0.4), (sx * 0.08, -0.58, -0.05), scale=(1, 0.6, 1.2), parent=head, seg=8))
        parts.append(cone(f'{name}_horn{sx}', 0.045, 0.012, 0.2, HORN, (sx * 0.2, -0.05, 0.36), rot=(0, R(sx * 45), 0), parent=head, seg=10))
    jaw = empty(f'{name}_jaw', (0, -0.3, -0.15), parent=head)
    parts.append(sphere(f'{name}_jawm', 0.16, PINK, (0, -0.1, -0.03), scale=(1.0, 1.0, 0.5), parent=jaw, seg=14))
    ears = []
    for sx in (-1, 1):
        ep = empty(f'{name}_earp{sx}', (sx * 0.26, 0.0, 0.18), parent=head)
        parts.append(sphere(f'{name}_ear{sx}', 0.13, hide, (sx * 0.1, 0, 0), scale=(1.0, 0.3, 0.55), parent=ep, seg=12))
        ears.append(ep)
    eyes = empty(f'{name}_eyes', (0, -0.28, 0.16), parent=head)
    for sx in (-1, 1):
        parts.append(sphere(f'{name}_ew{sx}', 0.055, WHITE, (sx * 0.2, 0, 0), scale=(0.6, 1.0, 1.0), parent=eyes, seg=12))
        parts.append(sphere(f'{name}_ep{sx}', 0.04, BLACK, (sx * 0.225, -0.02, 0), scale=(0.6, 1.0, 1.0), parent=eyes, seg=10))
    tail = empty(f'{name}_tail', (0, 1.15, 0.25), parent=body)
    parts.append(limb(f'{name}_tl', (0, 0, 0), (0, 0.12, -0.7), 0.035, hide, parent=tail))
    parts.append(lumpy(f'{name}_tuft', 0.08, mat('tuft', '#1A1410', 0.8), (0, 0.13, -0.78), parent=tail, amt=0.5, seg=10, scale=(0.8, 0.8, 1.5)))
    bell = None
    if rig:
        parts.append(torus(f'{name}_collar', 0.3, 0.035, LEATHER, (0, 0.32, -0.12), rot=(R(80), 0, 0), parent=head, seg=28, mseg=8))
        bell = cone(f'{name}_bell', 0.08, 0.05, 0.14, GOLD, (0, 0.0, -0.45), parent=head, seg=16)
    return dict(root=root, body=body, head=head, jaw=jaw, ears=ears, eyes=eyes, tail=tail, legs=legs, parts=parts, bell=bell)


def cow_life(cw, t0, t1):
    A.breathe(cw['body'], t0, t1, period=2.2, amt=0.015)
    A.blink(cw['eyes'], t0, t1, every=2.4)
    t = t0; k = 0
    while t < t1:                                   # chewing
        A.rot(cw['jaw'], t, (R(8 if k % 2 else 0), 0, R(4 if k % 4 < 2 else -4))); t += 0.22; k += 1
    t = t0; k = 0
    while t < t1:                                   # tail swish (slow arcs)
        A.rot(cw['tail'], t, (R(10), R(25 if k % 2 else -25), 0)); t += 0.8; k += 1
    t = t0 + 0.6; k = 0
    while t < t1:                                   # ear flicks
        e = cw['ears'][k % 2]; sx = -1 if k % 2 == 0 else 1
        A.rot(e, t - 0.05, (0, 0, 0)); A.rot(e, t + 0.08, (0, R(sx * 25), 0)); A.rot(e, t + 0.25, (0, 0, 0)); t += random.uniform(1.2, 2.0); k += 1


COW = cow('cow', (CX, 0, 0), heading=R(-55))
cow_life(COW, tCt, tG)
# C1: close on the cow; on "cattle" she turns to the camera with a double take (ears up)
A.rot(COW['head'], tCt, (R(-18), 0, R(-10)))                   # grazing-ish, head low
A.rot(COW['head'], tcat - 0.2, (R(-18), 0, R(-10)))
A.rot(COW['head'], tcat + 0.15, (R(8), 0, R(38))); A.rot(COW['head'], tcat + 0.3, (R(4), 0, R(33)))   # looks at us
A.rot(COW['head'], tcat + 0.5, (R(4), 0, R(8))); A.rot(COW['head'], tcat + 0.75, (R(6), 0, R(38)))    # double take
for e, sx in zip(COW['ears'], (-1, 1)):
    A.rot(e, tcat + 0.7, (0, 0, 0)); A.rot(e, tcat + 0.85, (R(-25), R(sx * 30), 0)); A.rot(e, tcat + 1.3, (0, 0, 0))
C.pose(tCt, (CX + 1.6, -5.4, 0.95), (CX - 0.45, -0.3, 1.55), cut=True); focus(tCt, 5.3, 2.8); lens(tCt, 30)
C.pose(t16 - 0.05, (CX + 1.2, -4.5, 0.95), (CX - 0.5, -0.35, 1.5))

# ----------------------------------------------------------------------------- C2 herd (X 750): instanced cows to the horizon
HX2 = 2500.0
rbox('hd_ground', (400, 400, 0.2), GRASS, (HX2, 100, -0.1), bevel=0.0)
src = cow('cowsrc', (0, 0, 0), rig=False)
bpy.context.view_layer.update()
cp = []
for o in src['parts']:
    o2 = o.copy(); o2.data = o.data.copy(); _link(o2); o2.parent = None
    o2.matrix_world = o.matrix_world.copy(); cp.append(o2)
for o in src['parts']:
    o.hide_render = True; o.hide_viewport = True
HERD = joined('HERDCOW', cp); HERD.location = (-999, -999, -60)
for o in HERD.data.materials:
    pass
hherd = patches('herdhide', '#EDE6DA', '#17130F', scale=1.3, lo=0.5, hi=0.53)
for i, m_ in enumerate(HERD.data.materials):
    if m_ and m_.name.startswith('cowsrc_hide'):
        HERD.data.materials[i] = hherd
k = 0
for gx in range(-9, 10):
    for gy in range(0, 16):
        x = HX2 + gx * 6.5 + random.uniform(-2.2, 2.2); y = 6 + gy * 7.5 + random.uniform(-2.5, 2.5)
        if random.random() < 0.15:
            continue
        inst(HERD, f'hc{k}', (x, y, 0), random.uniform(0, 6.28), random.uniform(0.9, 1.08)); k += 1
print('herd', k)
grass_field('gtH', HX2, 8, 30, 10, 250)
trees('trH', HX2, 150, 20, 80, 50, arc=(0.3, 2.8))
haze_cards('hzH', HX2, 0, dys=(60, 90, 130, 170))
C.pose(t16, (HX2 - 8, -2, 3.2), (HX2, 40, 0.5), cut=True); focus(t16, 20, 8.0); lens(t16, 28)
C.pose(tso - 0.05, (HX2 + 6, 0, 9.5), (HX2 + 2, 45, 0.0))

# ----------------------------------------------------------------------------- C3 five people share one cow
PEO = []
_h = R(-55); U = Vector((-math.sin(_h) * -1, math.cos(_h) * 1, 0))
U = Vector((math.sin(-_h), math.cos(_h), 0)) * 1.0
U = Vector((-(-math.sin(_h)), -(math.cos(_h)), 0)) * -1.0   # tail direction of the cow (head is -U)
Vp = Vector((U.y, -U.x, 0))                                  # perpendicular toward the camera side


def cow_spot(s_, v_, off=0.0):
    p_ = Vector((CX, 0, 0)) + U * s_ + Vp * v_
    tgt = Vector((CX, 0, 0)) + U * s_
    d_ = tgt - p_
    if d_.length < 1e-3:
        d_ = -U if s_ > 0 else U
    return (p_.x, p_.y, math.atan2(d_.x, -d_.y) + R(off))


spots = [cow_spot(-0.1, 1.15, 35), cow_spot(1.0, 1.1, -35), cow_spot(2.05, 0.02), cow_spot(0.6, -1.2), cow_spot(-0.5, -1.2)]
print('U', U, 'spots', spots)
looks = [HOOD_BLUE, JK[0], JK[1], JK[2], JK[3]]
for i, ((x, y, h), top) in enumerate(zip(spots, looks)):
    rg = person(f'c{i}', (x, y, 0), top, JEANS if i == 0 else TROUS[i % 2], SKIN if i == 0 else SKINS[i - 1], heading=h,
                hood=(i in (0, 2)), beard=(i == 3))
    show_between(rg['root'], tso, tG)
    PEO.append(rg)
ME = PEO[0]
for i, rg in enumerate(PEO):
    # each puts a hand on the cow on "share", staggered (overlapping timing)
    ts = tshare + 0.08 * i
    pose(rg, tso, **REST)
    pose(rg, ts, sh_R=(-55, -10, 0), el_R=(-25, 0, 0), torso=(8, 0, 0))
    life(rg, tso, tG)
# on "four strangers" the four turn their heads to our guy one after another (awkward), our guy waves
for i, rg in enumerate(PEO[1:]):
    tt = tfour - 0.1 + 0.14 * i
    A.rot(rg['head'], tt, (0, 0, R(random.choice((-35, 35)))))
    A.scl(rg['brows'], tt, (1, 1, 1)); A.scl(rg['brows'], tt + 0.12, (1, 1, 1.35))
pose(ME, tfour, sh_L=(-10, 100, 0), el_L=(0, 30, 0), head=(0, 0, -25))
pose(ME, tfour + 0.25, el_L=(0, 50, 0)); pose(ME, tfour + 0.5, el_L=(0, 15, 0)); pose(ME, tfour + 0.75, el_L=(0, 45, 0))
pose(ME, tstr + 0.6, sh_L=(0, 8, 0), el_L=(-12, 0, 0))
# the cow: looks around nervously at all of them, then moos on "strangers"
A.rot(COW['head'], tso, (R(4), 0, R(20))); A.rot(COW['head'], tshare + 0.2, (R(4), 0, R(-25)))
A.rot(COW['head'], tcow + 0.2, (R(6), 0, R(30)))
A.rot(COW['head'], tstr - 0.05, (R(-4), 0, R(10))); A.rot(COW['head'], tstr + 0.15, (R(18), 0, R(12)))
A.rot(COW['jaw'], tstr, (0, 0, 0)); A.rot(COW['jaw'], tstr + 0.15, (R(22), 0, 0)); A.rot(COW['jaw'], tstr + 0.7, (R(22), 0, 0)); A.rot(COW['jaw'], tstr + 0.85, (0, 0, 0))
A.rot(COW['head'], tstr + 0.85, (R(4), 0, R(15)))
# "Dibs on the front!": our guy dashes round to the head (arc, anticipation) and hugs it; the others react
r0 = ME['root']
x0_, y0_, h0_ = spots[0]
hf = Vector((CX, 0, 0)) - U * 2.2 + Vp * 0.2          # in front of the cow's face
hm = Vector((CX, 0, 0)) - U * 1.4 + Vp * 1.35
A.loc(r0, tdibs - 0.15, (x0_, y0_, 0)); A.loc(r0, tdibs - 0.05, (x0_ + 0.03, y0_ + 0.03, -0.04))   # crouch (anticipation)
A.rot(r0, tdibs - 0.15, (0, 0, h0_))
A.loc(r0, tdibs + 0.25, (hm.x, hm.y, 0.18)); A.loc(r0, tdibs + 0.5, (hf.x, hf.y, 0))
A.rot(r0, tdibs + 0.5, (0, 0, math.atan2(U.x, -U.y) + R(-10)))
A.loc(r0, tdibs + 0.62, (hf.x, hf.y, 0.02)); A.loc(r0, tdibs + 0.75, (hf.x, hf.y, 0))
pose(ME, tdibs + 0.45, sh_L=(-80, 30, 0), el_L=(-20, 0, 40), sh_R=(-80, -30, 0), el_R=(-20, 0, -40), torso=(12, 0, 0), head=(6, 0, 10))
pose(ME, tdibs + 0.75, sh_L=(-80, 10, 0), el_L=(-60, 0, 60), sh_R=(-80, -10, 0), el_R=(-60, 0, -60), torso=(16, 0, 0), head=(0, 0, 18))
A.rot(COW['head'], tdibs + 0.4, (R(4), 0, R(15))); A.rot(COW['head'], tdibs + 0.7, (R(-2), 0, R(0)))   # cow turns her head toward him
for i, rg in enumerate(PEO[1:]):
    tt = tfront + 0.05 + 0.1 * i
    if i % 2 == 0:
        pose(rg, tt, sh_L=(-10, 70, 0), el_L=(-70, 0, 20), sh_R=(-10, -70, 0), el_R=(-70, 0, -20))          # shrug
    else:
        pose(rg, tt, sh_R=(-15, -130, 0), el_R=(0, -113, 0))                                               # hand on head
C.pose(tso, (CX + 0.9, -6.6, 1.25), (CX + 0.1, 0, 1.5), cut=True); focus(tso, 6.5, 3.5); lens(tso, 28)
C.pose(tdibs - 0.1, (CX + 0.5, -6.0, 1.2), (CX - 0.15, -0.2, 1.45))
C.pose(tG - 0.05, (CX - 0.1, -5.2, 1.1), (CX - 0.6, -0.6, 1.4)); focus(tdibs, 5.0, 3.0)

# ================================================================ GOLD (X 900): the vault of all the gold ever mined
VX = 3000.0
tand = T('gold', 'and'); tgold = T('gold', 'gold'); tevery = T('gold', 'every'); tbar = T('gold', 'bar'); tcoin = T('gold', 'coin')
tring = T('gold', 'ring'); tmade = T('gold', 'made'); tyour = T('gold', 'your'); t27 = T('gold', '27'); tgram = T('gold', 'grams')
tone = T('gold', 'one'); tchunky = T('gold', 'chunky'); tring2 = T('gold', 'ring', 1); tE = T('ending')
rbox('v_floor', (30, 30, 0.1), FLOORV, (VX, 0, -0.05), bevel=0.0)
VW = rbox('v_back', (30, 0.3, 12), CONCRETE, (VX, 8, 6), bevel=0.0)
for sx in (-1, 1):
    rbox(f'v_side{sx}', (0.3, 30, 12), CONCRETE, (VX + sx * 9, 0, 6), bevel=0.0)
rbox('v_ceil', (30, 30, 0.3), CONCRETE, (VX, 0, 8), bevel=0.0)
rbox('v_front', (30, 0.3, 12), CONCRETE, (VX, -12, 6), bevel=0.0).visible_camera = False
# the round vault door on the back wall, with bolts and a wheel
VD = empty('vdoor', (VX + 4.2, 7.75, 3.0)); VD.rotation_euler = (R(90), 0, 0)
cyl('vd_disc', 2.2, 0.5, DSTEEL, (0, 0, 0), parent=VD, seg=64)
torus('vd_ring', 2.25, 0.12, STEEL, (0, 0, -0.26), parent=VD, seg=64)
for kb in range(16):
    a = kb * 2 * math.pi / 16
    cyl(f'vd_bolt{kb}', 0.09, 0.25, STEEL, (1.9 * math.cos(a), 1.9 * math.sin(a), -0.3), parent=VD, seg=12)
WHEEL = empty('vd_wheel', (0, 0, -0.45), parent=VD)
torus('vd_wh', 0.6, 0.05, STEEL, (0, 0, 0), parent=WHEEL, seg=40)
for kb in range(3):
    rbox(f'vd_sp{kb}', (1.2, 0.06, 0.06), STEEL, (0, 0, 0), rot=(0, 0, kb * math.pi / 3), parent=WHEEL, bevel=0.02)
A.spin_forever(WHEEL, tG, tyour, axis=2, turns=0.2)
# shelves of bars along the side walls (instanced), and the big pile in the middle
BAR = rbox('BAR', (0.52, 0.22, 0.14), GOLD, (-999, -999, -60), bevel=0.012)
k = 0
PILE = []
for layer in range(9):
    nx_ = 11 - layer; ny_ = 7 - layer // 2
    for ix in range(nx_):
        for iy in range(max(ny_, 1)):
            x = VX + (ix - (nx_ - 1) / 2) * 0.56 + (0.28 if layer % 2 else 0)
            y = (iy - (ny_ - 1) / 2) * 0.26 + 1.0
            z = 0.07 + 0.144 * layer
            o = inst(BAR, f'pb{k}', (x, y, z), R(random.uniform(-3, 3)), 1.0)
            PILE.append(o); k += 1
for side in (-1, 1):
    for shelf in range(4):
        rbox(f'v_shelf{side}{shelf}', (0.6, 9, 0.06), DSTEEL, (VX + side * 8.4, 2, 0.8 + shelf * 1.3), bevel=0.01)
        for ib in range(14):
            inst(BAR, f'sb{side}{shelf}{ib}', (VX + side * 8.35, -2.2 + ib * 0.6, 0.9 + shelf * 1.3), R(90), 1.0)
print('pile', len(PILE))
spot('v_sp1', (VX - 1.5, -1.5, 7.5), (0, 0, 0), 9000, 55, '#FFD9A0', size=0.4); aim(O['v_sp1'], (VX, 1.0, 0.4))
spot('v_sp2', (VX + 2.0, 2.5, 7.5), (0, 0, 0), 5000, 50, '#FFE6C0', size=0.4); aim(O['v_sp2'], (VX + 0.2, 1.0, 0.5))
area('v_rim', (VX + 3.5, 5.5, 3), (R(-60), 0, R(150)), 500, 3.0, '#8FB6FF')
area('v_fill', (VX - 4, -5, 2.5), (R(70), 0, R(-40)), 400, 4.0, '#9DBEFF')
area('v_key', (VX + 2.5, -4.5, 3.5), (R(60), 0, R(30)), 900, 3.0, '#FFD9A8')
# coins and rings rain onto the pile on "coin" and "ring"
COIN = cyl('COIN', 0.09, 0.016, GOLDR, (-999, -999, -60), seg=24, bevel=0.002)
RING = torus('RING', 0.065, 0.018, GOLDR, (-999, -999, -60), seg=24, mseg=8)
for i in range(70):
    src_ = COIN if i < 45 else RING
    t0 = (tcoin if i < 45 else tring) - 0.25 + random.uniform(0, 0.55)
    x = VX + random.uniform(-2.4, 2.4); y = random.uniform(0.2, 1.8)
    zt = 1.35 + random.uniform(-0.2, 0.2) - 0.45 * abs(x - VX)
    o = inst(src_, f'rain{i}', (x, y, 4.5), 0, random.uniform(0.9, 1.3))
    visible(o, t0)
    A.loc(o, t0, (x, y, 4.5)); A.loc(o, t0 + 0.55, (x, y, max(zt, 0.1))); A.loc(o, t0 + 0.68, (x + 0.02, y, max(zt, 0.1) + 0.06))
    A.loc(o, t0 + 0.8, (x + 0.03, y, max(zt, 0.1)))
    A.rot(o, t0, (R(random.uniform(0, 360)), R(random.uniform(0, 360)), 0)); A.rot(o, t0 + 0.55, (R(random.uniform(-20, 20)), R(random.uniform(-20, 20)), R(random.uniform(0, 360))))
C.pose(tG, (VX + 1.9, -6.6, 0.7), (VX + 0.2, 1.0, 1.8), cut=True); focus(tG, 7.2, 3.2); lens(tG, 30)
C.pose(tyour - 0.05, (VX + 0.8, -4.6, 0.95), (VX + 0.1, 1.0, 1.55)); focus(tbar, 5.4)

# ----------------------------------------------------------------------------- your share: one ring on a velvet cushion (X 1000)
RX = 3200.0
rbox('r_floor', (30, 30, 0.1), FLOORV, (RX, 0, -0.05), bevel=0.0)
rbox('r_back', (30, 0.3, 12), CONCRETE, (RX, 6, 6), bevel=0.0)
for sx in (-1, 1):
    rbox(f'r_side{sx}', (0.3, 30, 12), CONCRETE, (RX + sx * 9, 0, 6), bevel=0.0)
rbox('r_ceil', (30, 30, 0.3), CONCRETE, (RX, 0, 8), bevel=0.0)
rbox('r_front', (30, 0.3, 12), CONCRETE, (RX, -12, 6), bevel=0.0).visible_camera = False
VD2 = empty('vdoor2', (RX - 2.6, 5.8, 2.6)); VD2.rotation_euler = (R(90), 0, 0)
cyl('vd2_disc', 2.2, 0.5, DSTEEL, (0, 0, 0), parent=VD2, seg=64)
torus('vd2_ring', 2.25, 0.12, STEEL, (0, 0, -0.26), parent=VD2, seg=64)
for kb in range(16):
    a = kb * 2 * math.pi / 16
    cyl(f'vd2_bolt{kb}', 0.09, 0.25, STEEL, (1.9 * math.cos(a), 1.9 * math.sin(a), -0.3), parent=VD2, seg=12)
cyl('r_ped', 0.35, 1.1, nmat('ped', '#1A1C22', '#2A2D35', 8, 0.25, bump=0.05, coat=0.8), (RX, 0, 0.55), seg=40)
cyl('r_pedtop', 0.4, 0.06, DSTEEL, (RX, 0, 1.12), seg=40)
lumpy('r_cushion', 0.3, VELVET, (RX, 0, 1.24), amt=0.12, seg=28, scale=(1.0, 1.0, 0.32))
for kx in range(4):
    sphere(f'r_tass{kx}', 0.03, GOLD, (RX + 0.26 * math.cos(kx * 1.57 + 0.78), 0.26 * math.sin(kx * 1.57 + 0.78), 1.2), seg=8)
RG = empty('ringp', (RX, 0, 1.36))
torus('the_ring', 0.075, 0.022, GOLDR, (0, 0, 0), rot=(R(80), 0, 0), parent=RG, seg=48, mseg=16)
A.rot(RG, tyour, (0, 0, 0)); A.rot(RG, tone - 0.1, (0, 0, R(30)))
A.loc(RG, tone - 0.15, (RX, 0, 1.36)); A.loc(RG, tone + 0.35, (RX, 0, 1.52)); A.rot(RG, tone + 0.9, (0, 0, R(360)))
A.loc(RG, tE - 0.2, (RX, 0, 1.5))
spot('r_sp', (RX, -0.5, 5.5), (0, 0, 0), 2200, 22, '#FFE2B0', blend=0.6, size=0.2); aim(O['r_sp'], (RX, 0, 1.3))
area('r_rim', (RX + 2.0, 3.0, 2.0), (R(-60), 0, R(150)), 220, 2.0, '#8FB6FF')
area('r_fill', (RX - 2.5, -3, 1.6), (R(75), 0, R(-40)), 160, 3.0, '#9DBEFF')
area('r_key', (RX + 2.2, -2.6, 2.6), (R(60), 0, R(40)), 420, 2.0, '#FFD9A8')
# our guy leans in from the right with a magnifying glass, squints, then shrugs on "ring"
P4 = person('p4', (RX + 0.8, 0.4, 0), HOOD_BLUE, JEANS, SKIN, heading=R(-52))
show_between(P4['root'], tyour, tE)
MG = empty('mag', (0, 0, 0), parent=P4['grip_R'])
cyl('mag_h', 0.02, 0.2, wood('mh', '#3A2010', '#6A3E20', 20), (0, 0, -0.08), parent=MG, seg=10, bevel=0)
torus('mag_r', 0.09, 0.012, BLACK, (0, 0, -0.27), rot=(R(90), 0, 0), parent=MG, seg=28, mseg=8)
cyl('mag_g', 0.085, 0.01, GLASS, (0, 0, -0.27), rot=(R(90), 0, 0), parent=MG, seg=28, bevel=0)
pose(P4, tyour, **REST)
pose(P4, tyour + 0.4, torso=(20, 0, 0), head=(10, 0, 0), sh_R=(-95, -10, 0), el_R=(-40, 0, 0))   # lean in, glass up
A.loc(P4['root'], tyour, (RX + 0.95, 0.55, 0)); A.loc(P4['root'], tyour + 0.5, (RX + 0.72, 0.38, 0))
A.scl(P4['eyes'], t27, (1, 1, 1)); A.scl(P4['eyes'], t27 + 0.2, (1, 1, 0.45)); A.scl(P4['eyes'], tgram + 0.3, (1, 1, 0.45))   # squint
A.scl(P4['eyes'], tone, (1.25, 1, 1.35))                                                        # eyes wide at the spin
pose(P4, tone + 0.1, torso=(6, 0, 0), head=(-5, 0, 0))
pose(P4, tring2 - 0.05, sh_R=(-95, -10, 0), el_R=(-40, 0, 0), sh_L=(0, 8, 0))
pose(P4, tring2 + 0.25, sh_L=(-10, 70, 0), el_L=(-70, 0, 20), sh_R=(-30, -70, 0), el_R=(-70, 0, -20), head=(0, 0, 15))   # shrug
A.loc(P4['torso'], tring2, (0, 0, 0.95)); A.loc(P4['torso'], tring2 + 0.25, (0, 0, 0.99)); A.loc(P4['torso'], tring2 + 0.5, (0, 0, 0.95))
life(P4, tyour, tE)
C.pose(tyour, (RX - 0.1, -2.3, 1.42), (RX + 0.3, 0, 1.6), cut=True); focus(tyour, 2.2, 2.2); lens(tyour, 40)
C.pose(tone - 0.05, (RX + 0.05, -1.75, 1.4), (RX + 0.25, 0, 1.55)); focus(t27, 1.75, 2.0)
C.pose(tE - 0.05, (RX + 0.1, -1.45, 1.42), (RX + 0.22, 0, 1.52))

# ================================================================ ENDING (X 1200): land or gold? our guy between them, then waves
EX = 3500.0
tl2 = T('ending', 'land'); tg2 = T('ending', 'gold'); twhich = T('ending', 'which'); tcom = T('ending', 'comment'); tfol = T('ending', 'follow')
rbox('e_ground', (400, 400, 0.2), GRASS, (EX, 0, -0.1), bevel=0.0)
grass_field('gtE', EX, -1.5, 12, 8, 260)
trees('trE', EX, 20, 25, 90, 40, arc=(0.2, 2.9))
haze_cards('hzE', EX, 0, dys=(40, 70, 110))
for i in range(5):                                   # his fenced patch + the flag on the left
    inst(POST, f'ep{i}', (EX - 2.6 + 0.6 * i, 0.9, 0.65), 0, 1.0)
    inst(RAIL, f'er{i}', (EX - 2.3 + 0.6 * i, 0.9, 0.9), 0, (0.12, 1, 1))
FL2 = empty('flag2', (EX - 1.35, 0.3, 1.1))
cyl('flag2_pole', 0.025, 2.2, wood('pole2', '#8A6A4A', '#B8946A', 20), (0, 0, 0), parent=FL2, seg=10, bevel=0)
FL2C = empty('flag2c', (0, 0, 0.8), parent=FL2)
rbox('flag2_cloth', (0.7, 0.012, 0.45), FLAGR, (0.36, 0, 0), bevel=0.004, parent=FL2C)
t = 0.0; k = 0
while t < DUR:
    A.rot(FL2C, t, (0, 0, R(10 if k % 2 else -10))); t += 0.5; k += 1
cyl('e_ped', 0.3, 1.0, nmat('ped2', '#1A1C22', '#2A2D35', 8, 0.25, bump=0.05, coat=0.8), (EX + 1.35, 0.3, 0.5), seg=40)
lumpy('e_cush', 0.26, VELVET, (EX + 1.35, 0.3, 1.1), amt=0.12, seg=24, scale=(1.0, 1.0, 0.32))
RG2 = empty('ring2p', (EX + 1.35, 0.3, 1.24))
torus('e_ring', 0.075, 0.022, GOLDR, (0, 0, 0), rot=(R(80), 0, 0), parent=RG2, seg=48, mseg=16)
A.spin_forever(RG2, tE, DUR, axis=2, turns=1.0)
# the cow peeks in from behind on the right, chewing
COW2 = cow('cow2', (EX + 1.2, 3.2, 0), heading=R(-70))
cow_life(COW2, tE, DUR)
A.rot(COW2['head'], tE, (R(0), 0, R(20))); A.rot(COW2['head'], tcom, (R(6), 0, R(35)))
P5 = person('p5', (EX, -0.3, 0), HOOD_BLUE, JEANS, SKIN, heading=0)
show_between(P5['root'], tE, None)
pose(P5, tE, **REST)
pose(P5, tl2, head=(0, 0, 45), torso=(0, 0, 15), sh_R=(-80, -20, 0), el_R=(-10, 0, 0))            # points at the land
pose(P5, tg2, head=(0, 0, -45), torso=(0, 0, -15), sh_R=(0, -8, 0), el_R=(-12, 0, 0), sh_L=(-80, 20, 0), el_L=(-10, 0, 0))   # at the gold
pose(P5, twhich, head=(8, 0, 0), torso=(0, 0, 0), sh_L=(0, 8, 0), el_L=(-12, 0, 0), sh_R=(-15, -130, 0), el_R=(0, -113, 0))   # scratches head
A.rot(P5['head'], twhich + 0.3, (R(8), R(8), 0)); A.rot(P5['head'], twhich + 0.6, (R(8), R(-8), 0)); A.rot(P5['head'], twhich + 0.9, (R(8), R(6), 0))
pose(P5, tcom, head=(0, 0, 0), sh_R=(0, -8, 0), el_R=(-12, 0, 0))
A.scl(P5['mouth'], tcom, (1, 1, 1)); A.scl(P5['mouth'], tcom + 0.3, (1.5, 1, 0.5))
wave(P5, tfol, DUR)
life(P5, tE, DUR)
C.pose(tE, (EX + 0.2, -6.4, 1.1), (EX, 0.5, 1.6), cut=True); focus(tE, 6.1, 4.0); lens(tE, 30)
C.pose(DUR, (EX + 0.6, -5.2, 1.05), (EX + 0.05, 0.4, 1.55))

for o_ in (HW, VW):
    o_.visible_shadow = False
# ---------------------------------------------------------------- finish: eased curves everywhere, gentle handheld camera
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in A.fcurves(o):
            for kp in fc.keyframe_points:
                if kp.interpolation == 'BEZIER':
                    kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
C.handheld(strength=0.003, scale=42.0, loc_strength=0.006)
HOLDS = {A.F(t) - 1 for t in CUTS}
for fc in A.fcurves(cam):
    if fc.data_path in ('location', 'rotation_euler'):
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) in HOLDS:
                kp.interpolation = 'CONSTANT'
            else:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) - 1 in HOLDS or int(round(kp.co[0])) == 1:
                kp.handle_left_type = 'FREE'; kp.handle_right_type = 'FREE'
                kp.handle_left = (kp.co[0] - 4, kp.co[1]); kp.handle_right = (kp.co[0] + 4, kp.co[1])
for fc in A.fcurves(cam.data):
    if fc.data_path in ('lens', 'dof.focus_distance', 'dof.aperture_fstop'):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'

args = sys.argv
os.makedirs(os.path.join(HERE, 'build'), exist_ok=True)
json.dump(sorted(CUTS), open(os.path.join(HERE, 'build/cuts.json'), 'w'))
if '--campath' in args:
    for t in [x / 4 for x in range(int(DUR * 4))]:
        sc.frame_set(A.F(t)); print('CAM', t, tuple(round(v, 2) for v in cam.matrix_world.translation))
if '--stills' in args:
    ts = [float(v) for v in args[args.index('--stills') + 1].split(',')]
    od = os.environ.get('STILLDIR', os.path.join(HERE, 'out3d/stills'))
    os.makedirs(od, exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(A.F(t))
        bpy.context.scene.render.filepath = os.path.join(od, f't{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--render' in args:
    st_ = int(args[args.index('--step') + 1]) if '--step' in args else 1
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe = int(args[args.index('--to') + 1]) if '--to' in args else None
    od = os.environ.get('OUTDIR', os.path.join(HERE, 'out3d/frames'))
    render_frames(od, fs, fe, st_)
