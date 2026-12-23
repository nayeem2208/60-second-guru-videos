"""60 Second Guru: Blender 3D template library (since 23 Dec 2026).

A soft "toy / clay" 3D look in the channel's white and sky-blue brand: a curved
studio backdrop, soft area lights, rounded props, and the 3D host "Guru"
(curly black hair, warm brown skin, sky-blue hoodie with a white "60" badge).

Runs headless in the cloud with the pip wheel of Blender (`bpy`, Python 3.13):
    uv venv -p 3.13 ~/bvenv && uv pip install -p ~/bvenv/bin/python bpy numpy
Render engine: Cycles on CPU (Eevee needs a GPU). A video script imports this
file, builds shots with the helpers, then calls render_frames().

All times are in seconds; helpers convert to frames with F(t).
"""
import math
import bpy
import bmesh
from mathutils import Vector, Euler

FPS = 24
FONT_BIG = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
FONT_TALL = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'

BRAND = {
    'white': '#FFFFFF', 'paper': '#F5F8FB', 'sky': '#1E88E5', 'skyL': '#CFE7F8', 'navy': '#1F3A5F',
    'ink': '#13202E', 'red': '#E53935', 'yellow': '#FFD54F', 'grey': '#8A96A3', 'road': '#7D8DA1',
    'skin': '#C68B62', 'skinD': '#A9714B', 'hair': '#1B1B1F', 'hood': '#1E88E5', 'hoodD': '#1669B5',
}


def F(t):
    return int(round(t * FPS)) + 1


def hexrgb(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


# ---------------------------------------------------------------- scene setup
def reset(duration, res=(720, 1280), samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = F(duration)
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    world = bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = hexrgb('#EAF4FC')
    bg.inputs['Strength'].default_value = 0.9
    return sc


def mat(name, color, rough=0.5, emit=0.0, metal=0.0, coat=0.15):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    try:
        p.inputs['Coat Weight'].default_value = coat
    except KeyError:
        pass
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(color)
        p.inputs['Emission Strength'].default_value = emit
    return m


def emission_socket(m):
    return m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']


def _finish(obj, m, smooth=True):
    if m:
        obj.data.materials.append(m)
    if smooth and obj.type == 'MESH':
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj


def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def rbox(name, size, m, loc=(0, 0, 0), bevel=0.15, rot=(0, 0, 0), parent=None):
    """Rounded box: size (x, y, z) full lengths."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    b = obj.modifiers.new('bevel', 'BEVEL')
    b.width = min(bevel, min(size) * 0.49)
    b.segments = 4
    b.limit_method = 'NONE'
    obj.location = loc; obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    return _finish(obj, m)


def sphere(name, r, m, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, seg=32):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    obj.location = loc; obj.scale = scale
    if parent:
        obj.parent = parent
    return _finish(obj, m)


def cyl(name, r, depth, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=40, bevel=0.03):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me); bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    if bevel:
        b = obj.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 3
        b.limit_method = 'ANGLE'
    obj.location = loc; obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    _finish(obj, m)
    for poly in obj.data.polygons:
        poly.use_smooth = abs(poly.normal.z) < 0.5
    return obj


def capsule(name, r, length, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """A pill along local -Z from its origin (good for arms/legs: origin = joint)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z -= length
    bm.to_mesh(me); bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    obj.location = loc; obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    return _finish(obj, m)


def text3d(name, body, m, loc=(0, 0, 0), size=1.0, extrude=0.12, bevel=0.025, font=FONT_BIG,
           rot=(math.radians(90), 0, 0), parent=None, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.align_x = align
    cu.align_y = 'CENTER'
    obj = _link(bpy.data.objects.new(name, cu))
    obj.location = loc; obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    obj.data.materials.append(m)
    return obj


def empty(name, loc=(0, 0, 0), parent=None):
    e = _link(bpy.data.objects.new(name, None))
    e.location = loc
    if parent:
        e.parent = parent
    return e


# ---------------------------------------------------------------- studio
def studio(length=200, depth=30, height=24, radius=6, flash_keys=()):
    """A long curved cyclorama along X (floor at z=0, wall at y=depth/2).
    The wall fades white -> sky blue upward. flash_keys: [(t_on, t_off)] turn the
    whole backdrop sky blue (for the big-turn flash shots)."""
    prof = []
    y0, y1 = -depth / 2, depth / 2 - radius
    prof.append((y0, 0.0))
    prof.append((y1, 0.0))
    for k in range(1, 12):
        a = k / 12 * math.pi / 2
        prof.append((y1 + math.sin(a) * radius, radius - math.cos(a) * radius))
    prof.append((depth / 2, height))
    me = bpy.data.meshes.new('cyc')
    bm = bmesh.new()
    rows = []
    for x in (-length / 2, length / 2):
        rows.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me); bm.free()
    obj = _link(bpy.data.objects.new('cyclorama', me))
    for poly in obj.data.polygons:
        poly.use_smooth = True
    m = bpy.data.materials.new('cyc')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.9
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mapr = nt.nodes.new('ShaderNodeMapRange')
    mapr.inputs['From Min'].default_value = 1.0
    mapr.inputs['From Max'].default_value = 16.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexrgb('#FFFFFF')
    ramp.color_ramp.elements[1].color = hexrgb('#BFDDF5')
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = hexrgb(BRAND['sky'])
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mapr.inputs['Value'])
    nt.links.new(mapr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
    nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    fac = mix.inputs['Factor']
    fac.default_value = 0.0
    fac.keyframe_insert('default_value', frame=1)
    for (a, b) in flash_keys:
        for fr, v in ((F(a) - 1, 0), (F(a), 1), (F(b) - 1, 1), (F(b), 0)):
            fac.default_value = v
            fac.keyframe_insert('default_value', frame=max(1, fr))
    obj.data.materials.append(m)
    return obj


def lights():
    def area(name, loc, rot, size, energy, color='#FFFFFF'):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.size = size; ld.energy = energy; ld.color = hexrgb(color)[:3]
        o = _link(bpy.data.objects.new(name, ld))
        o.location = loc; o.rotation_euler = rot
        return o
    # key from front-left above, fill from right, rim from behind; follow the camera X via driver-free copies
    return [
        area('key', (-6, -10, 12), (math.radians(50), 0, math.radians(-25)), 10, 2600),
        area('fill', (8, -8, 5), (math.radians(70), 0, math.radians(40)), 8, 900, '#EAF4FF'),
        area('top', (0, 0, 16), (0, 0, 0), 14, 900),
    ]


def camera(lens=35):
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36
    cam = _link(bpy.data.objects.new('cam', cd))
    bpy.context.scene.camera = cam
    return cam


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def cam_key(cam, t, loc, target, lens=None):
    cam.location = loc
    look_at(cam, target)
    fr = F(t)
    cam.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_euler', frame=fr)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=fr)


def cam_cut(cam, t, loc, target, hold_from=None):
    """Hard cut: hold the previous pose until the frame before t, then jump."""
    fr = F(t)
    if hold_from is not None:
        pass
    cam.location = loc
    look_at(cam, target)
    cam.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_euler', frame=fr)


# ---------------------------------------------------------------- animation helpers
def visible(obj, t_on, t_off=None, children=True):
    """Show obj (and its children) only from t_on to t_off."""
    objs = [obj] + (list(obj.children_recursive) if children else [])
    for o in objs:
        for fr, hide in ((1, True), (F(t_on), False)) + (((F(t_off), True),) if t_off is not None else ()):
            if fr == 1 and F(t_on) <= 1:
                continue
            o.hide_render = hide
            o.keyframe_insert('hide_render', frame=fr)
            o.hide_viewport = hide
            o.keyframe_insert('hide_viewport', frame=fr)


def pop(obj, t, s=1.0, dur=0.3, overshoot=1.18, from_s=0.0):
    """Scale pop-in with overshoot at time t."""
    for tt, k in ((t, from_s), (t + dur * 0.6, overshoot), (t + dur, 1.0)):
        v = s * k if isinstance(s, (int, float)) else tuple(x * k for x in s)
        obj.scale = (v, v, v) if isinstance(v, (int, float)) else v
        obj.keyframe_insert('scale', frame=F(tt))


def key_loc(obj, t, loc):
    obj.location = loc
    obj.keyframe_insert('location', frame=F(t))


def key_rot(obj, t, rot):
    obj.rotation_euler = rot
    obj.keyframe_insert('rotation_euler', frame=F(t))


def key_scale(obj, t, sc):
    obj.scale = sc if not isinstance(sc, (int, float)) else (sc, sc, sc)
    obj.keyframe_insert('scale', frame=F(t))


def key_emit(m, t, strength):
    s = emission_socket(m)
    s.default_value = strength
    s.keyframe_insert('default_value', frame=F(t))


def jolt(obj, t, amp=0.15):
    """A quick shake of obj's location at time t (camera jolt)."""
    base = obj.location.copy()
    for i, (dt, dx) in enumerate(((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0))):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))
    obj.location = base


# ---------------------------------------------------------------- props
def car(name, color, label='', loc=(0, 0, 0), heading=0.0):
    """A rounded toy car, about 4 m long along +X, wheels on z=0."""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, heading)
    body = mat(f'{name}_body', color, rough=0.35, coat=0.6)
    glass = mat('glass', '#DDF0FF', rough=0.1, emit=0.15)
    tyre = mat('tyre', '#1E2630', rough=0.7)
    hub = mat('hub', '#E8EEF4', rough=0.3, metal=0.3)
    lamp = mat('headlamp', '#FFE680', emit=3.0)
    rbox(f'{name}_low', (4.0, 1.9, 0.9), body, (0, 0, 0.85), bevel=0.4, parent=root)
    rbox(f'{name}_cab', (2.3, 1.7, 0.95), body, (-0.25, 0, 1.6), bevel=0.42, parent=root)
    rbox(f'{name}_winL', (1.9, 0.05, 0.55), glass, (-0.25, -0.86, 1.68), bevel=0.2, parent=root)
    rbox(f'{name}_winR', (1.9, 0.05, 0.55), glass, (-0.25, 0.86, 1.68), bevel=0.2, parent=root)
    rbox(f'{name}_winF', (0.05, 1.45, 0.55), glass, (0.92, 0, 1.68), bevel=0.2, parent=root)
    for i, (x, y) in enumerate(((1.25, -0.95), (-1.25, -0.95), (1.25, 0.95), (-1.25, 0.95))):
        cyl(f'{name}_tyre{i}', 0.5, 0.38, tyre, (x, y, 0.5), (math.radians(90), 0, 0), parent=root, bevel=0.1)
        cyl(f'{name}_hub{i}', 0.22, 0.42, hub, (x, y, 0.5), (math.radians(90), 0, 0), parent=root, bevel=0.04)
    sphere(f'{name}_lampL', 0.16, lamp, (1.98, -0.6, 0.95), parent=root)
    sphere(f'{name}_lampR', 0.16, lamp, (1.98, 0.6, 0.95), parent=root)
    if label:
        white = mat('white_txt', '#FFFFFF', rough=0.4)
        text3d(f'{name}_label', label, white, (0.0, -0.97, 0.9), size=0.55, extrude=0.03, bevel=0.008,
               rot=(math.radians(90), 0, 0), parent=root)
    return root


def traffic_light(name, loc=(0, 0, 0), scale=1.0, state=None):
    """Pole + housing with red/amber/green lamps. state: list of (t, 'red'|'amber'|'green')."""
    root = empty(name, loc)
    root.scale = (scale, scale, scale)
    pole = mat('pole', '#5A6878', rough=0.4, metal=0.4)
    house = mat('house', '#1C2733', rough=0.35)
    cyl(f'{name}_pole', 0.12, 3.2, pole, (0, 0, 1.6), parent=root)
    rbox(f'{name}_box', (0.9, 0.7, 2.3), house, (0, 0, 4.1), bevel=0.25, parent=root)
    lamps = {}
    for i, c in enumerate(('red', 'amber', 'green')):
        col = {'red': BRAND['red'], 'amber': '#FFB300', 'green': '#2EBD6B'}[c]
        m = bpy.data.materials.new(f'{name}_{c}')
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = hexrgb(col)
        p.inputs['Emission Color'].default_value = hexrgb(col)
        p.inputs['Emission Strength'].default_value = 0.0
        p.inputs['Roughness'].default_value = 0.2
        lamps[c] = m
        sphere(f'{name}_{c}', 0.28, m, (0, -0.3, 4.8 - i * 0.7), scale=(1, 0.6, 1), parent=root)
        rbox(f'{name}_visor{i}', (0.7, 0.35, 0.08), house, (0, -0.45, 5.12 - i * 0.7), bevel=0.03, parent=root)
    for (t, s) in (state or [(0, 'red')]):
        for c, m in lamps.items():
            key_emit(m, t, 6.0 if c == s else 0.0)
            # dim base colour when off
            p = m.node_tree.nodes['Principled BSDF']
            base = {'red': BRAND['red'], 'amber': '#FFB300', 'green': '#2EBD6B'}[c]
            p.inputs['Base Color'].default_value = hexrgb(base) if c == s else hexrgb('#3A4552')
            p.inputs['Base Color'].keyframe_insert('default_value', frame=F(t))
    return root


def road(name, x0, x1, y=0.0, width=6.0, lanes=2):
    asphalt = mat('asphalt', BRAND['road'], rough=0.8)
    paint = mat('paint', '#FFFFFF', rough=0.5)
    root = empty(name, ((x0 + x1) / 2, y, 0))
    L = x1 - x0
    rbox(f'{name}_slab', (L, width, 0.12), asphalt, (0, 0, 0.06), bevel=0.05, parent=root)
    if lanes == 2:
        n = int(L / 2.2)
        for i in range(n):
            rbox(f'{name}_dash{i}', (1.2, 0.18, 0.03), paint, (-L / 2 + 1 + i * 2.2, 0, 0.13), bevel=0.01, parent=root)
    return root


def bean(name, color, loc=(0, 0, 0), scale=1.0):
    """A simple pill-shaped person (body + head + two legs) for stand-in figures."""
    root = empty(name, loc)
    root.scale = (scale,) * 3
    m = mat(f'{name}_m', color, rough=0.4, coat=0.4)
    sphere(f'{name}_body', 0.6, m, (0, 0, 1.55), scale=(1, 0.85, 1.25), parent=root)
    sphere(f'{name}_head', 0.48, m, (0, 0, 2.75), parent=root)
    eye = mat('eye_white', '#FFFFFF', rough=0.3)
    sphere(f'{name}_eye', 0.13, eye, (0.38, -0.2, 2.82), parent=root)
    legs = []
    for i, x in enumerate((-0.25, 0.25)):
        hip = empty(f'{name}_hip{i}', (0, x * 0.6, 0.95), parent=root)
        capsule(f'{name}_leg{i}', 0.18, 0.55, m, (0, 0, 0), parent=hip)
        legs.append(hip)
    return root, legs


def walk_cycle(legs, t0, t1, rate=2.0, amp=0.6):
    """Swing two leg pivots (rotating about local Y) between t0 and t1."""
    n = int((t1 - t0) * rate * 2) + 1
    for k in range(n + 1):
        t = t0 + k / (rate * 2)
        if t > t1:
            t = t1
        s = amp if k % 2 == 0 else -amp
        for i, leg in enumerate(legs):
            key_rot(leg, t, (0, s if i == 0 else -s, 0))


# ---------------------------------------------------------------- the host "Guru"
def host(parent=None, loc=(0, 0, 0), scale=1.0):
    """Builds Guru (waist up). Returns a dict of parts for animation.
    Local axes: +Z up, -Y towards the camera."""
    skin = mat('skin', BRAND['skin'], rough=0.55, coat=0.05)
    skinD = mat('skinD', BRAND['skinD'], rough=0.6)
    hair = mat('hair', BRAND['hair'], rough=0.6, coat=0.2)
    hood = mat('hood', BRAND['hood'], rough=0.7)
    hoodD = mat('hoodD', BRAND['hoodD'], rough=0.7)
    white = mat('white', '#FFFFFF', rough=0.4)
    ink = mat('ink', BRAND['ink'], rough=0.3, coat=0.8)
    mouthm = mat('mouth', '#5B2A22', rough=0.6)
    root = empty('guru', loc, parent=parent)
    root.scale = (scale,) * 3
    # body (hoodie) + white tee + hood ring + badge
    sphere('g_body', 1.0, hood, (0, 0, -0.9), scale=(1.15, 0.85, 1.25), parent=root)
    sphere('g_tee', 0.3, white, (0, -0.66, -0.12), scale=(0.8, 0.4, 0.7), parent=root)
    tor = bpy.data.meshes.new('g_hoodring')
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=0.62, radius2=0.5, depth=0.32)
    bm.to_mesh(tor); bm.free()
    ring = _link(bpy.data.objects.new('g_hoodring', tor)); ring.parent = root
    ring.location = (0, 0.05, 0.22); ring.rotation_euler = (math.radians(-12), 0, 0)
    sol = ring.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.16
    sub = ring.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    _finish(ring, hoodD)
    cyl('g_badge', 0.22, 0.06, white, (0.55, -0.83, -0.35), (math.radians(80), 0, math.radians(8)), parent=root, bevel=0.02)
    text3d('g_badge_txt', '60', mat('badge_txt', BRAND['sky'], rough=0.4), (0.555, -0.88, -0.36), size=0.2, extrude=0.015,
           bevel=0.004, rot=(math.radians(80), 0, math.radians(8)), parent=root)
    # neck + head
    cyl('g_neck', 0.24, 0.5, skinD, (0, 0, 0.35), parent=root, bevel=0.05)
    head = empty('g_head', (0, 0, 1.25), parent=root)
    sphere('g_face', 0.82, skin, (0, 0, 0), scale=(1.0, 0.95, 1.05), parent=head)
    sphere('g_earL', 0.18, skin, (-0.8, 0.02, 0.0), scale=(0.6, 1, 1.2), parent=head)
    sphere('g_earR', 0.18, skin, (0.8, 0.02, 0.0), scale=(0.6, 1, 1.2), parent=head)
    sphere('g_nose', 0.12, skinD, (0, -0.83, -0.08), scale=(1, 0.8, 1), parent=head)
    # curly hair: a cap of spheres
    sphere('g_haircap', 0.83, hair, (0, 0.06, 0.18), scale=(1.03, 1.0, 0.92), parent=head)
    k = 0
    for ring_i, (el, n, rr) in enumerate(((0.95, 14, 0.22), (0.62, 12, 0.24), (0.3, 8, 0.25), (0.0, 1, 0.26))):
        for j in range(n):
            az = j / n * 2 * math.pi + ring_i * 0.4
            if el < 0.9 and math.sin(az) < -0.55 and ring_i > 0:
                pass
            x = math.cos(az) * math.cos(el) * 0.82
            y = math.sin(az) * math.cos(el) * 0.82
            z = 0.25 + math.sin(el) * 0.7
            if ring_i == 0:
                z = 0.32
                if math.sin(az) < -0.2:  # leave the forehead free
                    z = 0.55
            sphere(f'g_curl{k}', rr, hair, (x, y + 0.04, z), parent=head, seg=16); k += 1
    # eyes, pupils, highlights, brows, mouth
    eyes, pupils = [], []
    for side, x in (('L', -0.3), ('R', 0.3)):
        e = sphere(f'g_eye{side}', 0.17, white, (x, -0.72, 0.08), scale=(1, 0.6, 1.15), parent=head)
        p = sphere(f'g_pupil{side}', 0.085, ink, (x + 0.02, -0.82, 0.07), scale=(1, 0.6, 1.1), parent=head)
        sphere(f'g_glint{side}', 0.03, mat('glint', '#FFFFFF', emit=2.0), (x + 0.05, -0.87, 0.12), parent=head)
        eyes.append(e); pupils.append(p)
    brows = []
    for side, x in (('L', -0.3), ('R', 0.3)):
        b = capsule(f'g_brow{side}', 0.045, 0.22, hair, (x + (0.11 if x < 0 else -0.11), -0.76, 0.34),
                    (0, math.radians(90 if x < 0 else -90), 0), parent=head)
        brows.append(b)
    mouth = sphere('g_mouth', 0.17, mouthm, (0, -0.76, -0.35), scale=(1.2, 0.5, 0.35), parent=head)
    # arms: shoulder pivots with upper arm + hand
    arms = {}
    for side, x in (('L', -1.05), ('R', 1.05)):
        sh = empty(f'g_sh{side}', (x, -0.05, -0.35), parent=root)
        capsule(f'g_arm{side}', 0.24, 0.95, hood, (0, 0, 0), parent=sh)
        sphere(f'g_hand{side}', 0.24, skin, (0, 0, -1.25), parent=sh)
        arms[side] = sh
    return {'root': root, 'head': head, 'mouth': mouth, 'eyes': eyes, 'brows': brows, 'arms': arms, 'pupils': pupils}


# arm poses: shoulder rotation (x, y, z) in degrees for L and R (arm hangs along -Z)
POSES = {
    # shoulder rotation (x, y, z) in degrees; y raises the arm sideways (L +, R -), x < 0 swings it forward
    'talk':  {'L': (-10, 14, 0),   'R': (-55, -30, 0)},
    'shock': {'L': (-25, 145, 0),  'R': (-25, -145, 0)},
    'point': {'L': (-5, 12, 0),    'R': (-20, -160, 0)},
    'shrug': {'L': (-35, 75, 0),   'R': (-35, -75, 0)},
    'wave':  {'L': (-5, 12, 0),    'R': (0, -140, 0)},
}

def host_pose(h, t, pose, dur=0.18):
    """Blend to `pose` over dur seconds starting at t."""
    p = POSES[pose]
    for side in ('L', 'R'):
        sh = h['arms'][side]
        key_rot(sh, t, tuple(math.radians(a) for a in sh.rotation_euler) if False else sh.rotation_euler.copy())
        key_rot(sh, t + dur, tuple(math.radians(a) for a in p[side]))
    brow_up = 0.42 if pose == 'shock' else 0.34
    for b in h['brows']:
        key_loc(b, t, b.location.copy())
        key_loc(b, t + dur, (b.location.x, b.location.y, brow_up))
    eye_s = 1.3 if pose == 'shock' else 1.15
    for e in h['eyes']:
        key_scale(e, t, e.scale.copy())
        key_scale(e, t + dur, (1, 0.6, eye_s))


def host_set_pose(h, t, pose):
    """Set a pose immediately (frame-exact) at t."""
    p = POSES[pose]
    for side in ('L', 'R'):
        key_rot(h['arms'][side], t, tuple(math.radians(a) for a in p[side]))


def host_lipsync(h, words, t_offset=0.0, open_z=0.75, closed_z=0.2):
    """Open and close the mouth on each spoken word (words: [{start, end}] in seconds)."""
    m = h['mouth']
    key_scale(m, 0, (1.2, 0.5, closed_z))
    for w in words:
        a, b = w['start'] + t_offset, w['end'] + t_offset
        if b - a < 0.06:
            b = a + 0.06
        key_scale(m, a, (1.2, 0.5, closed_z))
        mid = (a + b) / 2
        key_scale(m, mid, (1.1, 0.5, open_z))
        key_scale(m, b, (1.2, 0.5, closed_z * 1.3))


def host_blinks(h, duration, every=3.1, start=1.2):
    t = start
    while t < duration:
        for e in h['eyes']:
            sc = e.scale.copy()
            key_scale(e, t - 0.05, sc)
            key_scale(e, t, (1, 0.6, 0.12))
            key_scale(e, t + 0.08, sc)
        t += every


def host_idle(h, duration, amp=0.04):
    """Gentle breathing bob and head tilt so the host is never still."""
    r = h['root']; hd = h['head']
    base = r.location.copy()
    t = 0.0
    k = 0
    while t <= duration + 0.5:
        key_loc(r, t, (base.x, base.y, base.z + (amp if k % 2 else -amp)))
        key_rot(hd, t, (math.radians(3 if k % 2 else -2), math.radians(4 if k % 3 == 0 else -4), 0))
        t += 0.9; k += 1


# ---------------------------------------------------------------- render
def render_frames(out_dir, frame_start=None, frame_end=None, step=1):
    sc = bpy.context.scene
    fs = frame_start or sc.frame_start
    fe = frame_end or sc.frame_end
    import os
    os.makedirs(out_dir, exist_ok=True)
    for fr in range(fs, fe + 1, step):
        path = os.path.join(out_dir, f'{fr:05d}.png')
        if os.path.exists(path):
            continue
        sc.frame_set(fr)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
