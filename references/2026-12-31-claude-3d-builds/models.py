"""Model preview for the 31 Dec Claude 3D Builds video, built from the owner's references (clean white + royal blue + orange).
Renders: hero shot (guy at desk, robot, holographic house) and a cast lineup (bird, printer, monster, robot)."""
import sys, math, os
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy
from lib3d import *  # noqa
from lib3d import _finish, _link
D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
RES = tuple(int(x) for x in os.environ.get('RES', '1080x1920').split('x'))
sc = reset(3.0, res=RES, samples=int(os.environ.get('SAMPLES', 24)))
sc.cycles.use_adaptive_sampling = True
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Base Contrast'
except Exception:
    pass
W = sc.world.node_tree.nodes['Background']
W.inputs['Color'].default_value = hexrgb('#DCE8FF'); W.inputs['Strength'].default_value = 0.9
sc.view_settings.exposure = 0.35   # cool blue ambient = blue shadows


def M(name, hexc, rough=0.55, coat=0.0, emit=0.0, metal=0.0):
    return mat(name, hexc, rough=rough, coat=coat, emit=emit, metal=metal)


def grad_mat(name, c0, c1, scale=2.0, rough=0.6):
    """Matte paint with a soft gradient + faint noise (the gentle colour variation in the references)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = m.node_tree; p = g.nodes['Principled BSDF']
    n = g.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3
    r = g.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexrgb(c0); r.color_ramp.elements[1].color = hexrgb(c1)
    g.links.new(n.outputs['Fac'], r.inputs['Fac']); g.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    return m


BLUE = M('blue', '#1F57D6', 0.45, coat=0.3)
BLUE2 = M('blue2', '#3B78F0', 0.5)
NAVY = M('navy', '#13245A', 0.5)
WHITE = grad_mat('white', '#F4F7FD', '#FFFFFF', 3, 0.5)
WALL = grad_mat('wall', '#EEF3FD', '#F7FAFF', 1.2, 0.9)
FLOOR = grad_mat('floor', '#D6E2F8', '#E4ECFB', 1.5, 0.3)
ORANGE = M('orange', '#FF7A12', 0.45, coat=0.2)
TEAL = grad_mat('leaf', '#1D7FA8', '#2FA3B8', 4, 0.5)
GREEN = grad_mat('hedge', '#2E8F5B', '#4DB070', 6, 0.6)
SKIN = grad_mat('skin', '#D99A70', '#E7AE86', 5, 0.55)
HAIR = M('hair', '#121A33', 0.45, coat=0.4)
HOOD = grad_mat('hoodie', '#C9D1E2', '#DCE2EE', 6, 0.75)
PANTS = grad_mat('pants', '#17224A', '#22305E', 6, 0.7)
RED = M('red', '#C8202B', 0.4, coat=0.4)
BLACK = M('black', '#0B0F1E', 0.25, coat=0.8)
GLASS = M('glass', '#3F86F2', 0.08, coat=1.0, emit=0.25)
GLOW = M('glow', '#7FE3FF', 0.2, emit=4.0)
GLOWW = M('glowW', '#FFFFFF', 0.2, emit=3.0)
SCREEN = M('screen', '#5C9BFF', 0.2, emit=1.4)
PINK = M('pink', '#FF6F80', 0.4, emit=0.4)
GREY = M('grey', '#8D99B3', 0.4, metal=0.3)
WOOD = grad_mat('woodO', '#D9762B', '#F08A3A', 30, 0.5)


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=12)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return _finish(o, m)


def cone(name, r1, r2, d, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=24):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=d, vertices=seg)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return _finish(o, m)


def limb(name, a, b, r, m, parent=None):
    """Capsule from point a to point b."""
    from mathutils import Vector
    a = Vector(a); b = Vector(b); d = b - a
    o = capsule(name, r, d.length, m, (0, 0, 0), parent=parent)
    o.location = a
    o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()   # capsule grows along local -Z
    return o


def plant(name, loc, s=1.0, pot=WHITE):
    root = empty(name, loc)
    cyl(f'{name}_pot', 0.22 * s, 0.4 * s, pot, (0, 0, 0.2 * s), parent=root, seg=24)
    for i in range(9):
        a = i * 0.7
        lf = sphere(f'{name}_l{i}', 0.2 * s, TEAL, (0.18 * s * math.cos(a), 0.18 * s * math.sin(a), 0.62 * s + 0.08 * s * (i % 3)),
                    scale=(0.45, 1.0, 0.12), parent=root, seg=16)
        lf.rotation_euler = (D(35), 0, a + D(90))
    return root


# ================================================================ HERO SET: bedroom-workspace look
def room(x):
    rbox('floor', (16, 14, 0.1), FLOOR, (x, 0, -0.05), bevel=0.0)
    rbox('wall', (16, 0.2, 9), WALL, (x, 4.0, 4.5), bevel=0.0)
    rbox('wallR', (0.2, 14, 9), WALL, (x + 5.0, 0, 4.5), bevel=0.0)
    # window with skyline + blinds on the right part of the back wall
    rbox('winframe', (3.4, 0.15, 3.0), BLUE2, (x + 3.0, 3.88, 3.4), bevel=0.04)
    rbox('winsky', (3.1, 0.05, 2.7), M('sky', '#BFD7FF', emit=1.6), (x + 3.0, 3.8, 3.4), bevel=0.0)
    for i, (dx, h) in enumerate(((-1.2, 1.2), (-0.8, 1.9), (-0.35, 1.4), (0.1, 2.3), (0.55, 1.6), (0.95, 2.0), (1.3, 1.1))):
        rbox(f'sky{i}', (0.38, 0.04, h), M(f'bld{i}', '#8EB2F5', emit=0.9), (x + 3.0 + dx, 3.75, 2.05 + h / 2), bevel=0.0)
    for k in range(9):
        rbox(f'blind{k}', (3.2, 0.06, 0.05), WHITE, (x + 3.0, 3.7, 4.65 - k * 0.14), bevel=0.01)
    rbox('winbar', (0.06, 0.08, 2.7), BLUE2, (x + 3.0, 3.72, 3.4), bevel=0.0)
    # shelves with books and a plant, a picture frame
    for j, z in enumerate((3.6, 4.7)):
        rbox(f'shelf{j}', (2.2, 0.4, 0.08), WHITE, (x - 2.4, 3.75, z), bevel=0.02)
        for i in range(6):
            col = (BLUE, WHITE, NAVY, BLUE2, ORANGE, BLUE)[(i + j) % 6]
            hb = 0.42 + 0.08 * ((i * 3 + j) % 3)
            rbox(f'book{j}{i}', (0.12, 0.3, hb), col, (x - 3.25 + i * 0.15, 3.72, z + 0.04 + hb / 2), rot=(0, D(-8) if i == 5 else 0, 0), bevel=0.015)
    plant('shelfplant', (x - 1.75, 3.7, 4.74), 0.7)
    rbox('frame', (1.0, 0.06, 1.3), WHITE, (x - 0.5, 3.86, 3.7), bevel=0.03)
    rbox('framepic', (0.82, 0.04, 1.1), M('pic', '#6E9BF2', emit=0.4), (x - 0.5, 3.82, 3.7), bevel=0.0)
    plant('floorplant', (x - 3.6, 2.4, 0), 1.9, pot=WHITE)
    # light streak on the floor/wall (sun through blinds is real light, see sun below)


def desk(x, y):
    rbox('desktop', (4.4, 1.6, 0.1), WHITE, (x, y, 1.5), bevel=0.03)
    for sx in (-1, 1):
        rbox(f'leg{sx}', (0.1, 1.4, 1.45), BLUE, (x + sx * 2.05, y, 0.73), bevel=0.03)
    rbox('drawers', (1.1, 1.4, 1.35), BLUE2, (x + 1.45, y, 0.75), bevel=0.04)
    for k in range(3):
        rbox(f'dh{k}', (0.35, 0.03, 0.05), NAVY, (x + 1.45, y - 0.71, 1.15 - k * 0.4), bevel=0.01)
    # laptop
    lp = empty('laptop', (x - 0.2, y - 0.1, 1.56))
    rbox('lp_base', (1.2, 0.8, 0.05), NAVY, (0, 0, 0.025), bevel=0.02, parent=lp)
    hinge = empty('lp_hinge', (0, 0.4, 0.05), parent=lp); hinge.rotation_euler = (D(-105), 0, 0)
    rbox('lp_lid', (1.2, 0.05, 0.8), NAVY, (0, 0, 0.4), bevel=0.02, parent=hinge)
    rbox('lp_scr', (1.08, 0.01, 0.68), SCREEN, (0, -0.03, 0.4), bevel=0.0, parent=hinge)
    rbox('mug', (0.01, 0.01, 0.01), WHITE, (0, 0, -5))
    cyl('mugb', 0.12, 0.24, BLUE, (x - 1.6, y + 0.2, 1.67), seg=24)
    torus('mugh', 0.07, 0.022, BLUE, (x - 1.47, y + 0.2, 1.68), rot=(D(90), 0, 0))
    # phone on stand
    rbox('phone', (0.3, 0.04, 0.55), NAVY, (x + 0.75, y + 0.35, 1.85), rot=(D(-12), 0, 0), bevel=0.04)
    rbox('phonescr', (0.26, 0.01, 0.48), SCREEN, (x + 0.75, y + 0.32, 1.85), rot=(D(-12), 0, 0), bevel=0.0)
    plant('deskplant', (x + 1.3, y + 0.45, 1.55), 0.55)
    # desk lamp
    cyl('lampb', 0.18, 0.05, NAVY, (x - 1.9, y + 0.5, 1.58), seg=24)
    limb('lampa1', (x - 1.9, y + 0.5, 1.6), (x - 1.75, y + 0.45, 2.4), 0.03, NAVY)
    limb('lampa2', (x - 1.75, y + 0.45, 2.4), (x - 1.35, y + 0.3, 2.55), 0.03, NAVY)
    cone('lamph', 0.22, 0.08, 0.3, NAVY, (x - 1.3, y + 0.28, 2.45), rot=(D(30), D(-20), 0))
    sphere('lampbulb', 0.08, M('bulb', '#FFE7B0', emit=6), (x - 1.27, y + 0.25, 2.33), seg=12)


def chair(x, y):
    root = empty('chair', (x, y, 0))
    rbox('seat', (1.0, 1.0, 0.18), BLUE, (0, 0, 0.95), bevel=0.08, parent=root)
    rbox('back', (1.0, 0.16, 1.2), BLUE, (0, 0.55, 1.65), rot=(D(-8), 0, 0), bevel=0.1, parent=root)
    cyl('post', 0.06, 0.6, NAVY, (0, 0, 0.6), parent=root, seg=16)
    for i in range(5):
        a = i * 2 * math.pi / 5
        rbox(f'cl{i}', (0.55, 0.08, 0.06), NAVY, (0.27 * math.cos(a), 0.27 * math.sin(a), 0.2), rot=(0, 0, a), bevel=0.02, parent=root)
        sphere(f'cw{i}', 0.07, BLACK, (0.52 * math.cos(a), 0.52 * math.sin(a), 0.07), parent=root, seg=12)
    for sx in (-1, 1):
        rbox(f'arm{sx}', (0.1, 0.6, 0.06), NAVY, (sx * 0.55, 0.05, 1.3), bevel=0.02, parent=root)
    return root


def guy(loc):
    """Stylized young guy, seated, one hand on head, one arm pointing (guy-desk-holo-house.png)."""
    from mathutils import Vector
    root = empty('guy', loc)
    P = lambda *v: v
    # torso (hoodie)
    sphere('g_torso', 0.62, HOOD, (0, 0.05, 1.65), scale=(1.0, 0.75, 1.15), parent=root, seg=40)
    torus('g_hood', 0.34, 0.12, HOOD, (0, 0.15, 2.28), rot=(D(70), 0, 0), parent=root)
    for sx in (-1, 1):
        limb(f'g_str{sx}', (sx * 0.1, -0.45, 2.05), (sx * 0.12, -0.52, 1.7), 0.015, WHITE, parent=root)
        sphere(f'g_tip{sx}', 0.03, WHITE, (sx * 0.12, -0.52, 1.68), parent=root, seg=10)
    rbox('g_pocket', (0.6, 0.06, 0.28), HOOD, (0, -0.5, 1.4), bevel=0.06, parent=root)
    # head
    cyl('g_neck', 0.13, 0.25, SKIN, (0, 0.0, 2.25), parent=root, seg=24)
    head = sphere('g_head', 0.36, SKIN, (0, -0.05, 2.62), scale=(0.95, 0.95, 1.08), parent=root, seg=48)
    sphere('g_jaw', 0.28, SKIN, (0, -0.12, 2.47), scale=(0.95, 0.9, 0.8), parent=root, seg=32)
    for sx in (-1, 1):
        sphere(f'g_ear{sx}', 0.08, SKIN, (sx * 0.35, -0.02, 2.6), scale=(0.5, 0.8, 1.1), parent=root, seg=16)
        sphere(f'g_eyew{sx}', 0.065, WHITE, (sx * 0.13, -0.36, 2.66), scale=(1.0, 0.5, 1.2), parent=root, seg=16)
        sphere(f'g_eye{sx}', 0.04, BLACK, (sx * 0.135, -0.39, 2.66), scale=(1.0, 0.5, 1.2), parent=root, seg=16)
        rbox(f'g_brow{sx}', (0.13, 0.03, 0.03), HAIR, (sx * 0.13, -0.36, 2.79), rot=(0, D(-14 * sx), 0), bevel=0.01, parent=root)
        sphere(f'g_cheek{sx}', 0.05, M(f'blush{sx}', '#F08A7A', 0.6), (sx * 0.22, -0.32, 2.52), scale=(1.2, 0.3, 0.8), parent=root, seg=12)
    sphere('g_nose', 0.04, SKIN, (0, -0.4, 2.58), scale=(0.8, 0.9, 1.0), parent=root, seg=12)
    sphere('g_mouth', 0.09, M('mouth', '#5A1620', 0.5), (0, -0.36, 2.43), scale=(1.1, 0.35, 0.8), parent=root, seg=20)
    sphere('g_tongue', 0.05, PINK, (0, -0.39, 2.4), scale=(1.1, 0.3, 0.6), parent=root, seg=12)
    # wavy hair: clumps
    for i, (x, y, z, r, s) in enumerate(((-0.15, 0.0, 2.95, 0.22, (1.2, 1.1, 0.8)), (0.15, -0.02, 2.97, 0.23, (1.2, 1.1, 0.85)), (0.0, -0.22, 2.95, 0.2, (1.5, 0.7, 0.75)),
                                        (-0.32, 0.05, 2.8, 0.15, (0.7, 1.1, 1.2)), (0.32, 0.05, 2.82, 0.15, (0.7, 1.1, 1.2)), (0.0, 0.18, 2.8, 0.3, (1.15, 0.9, 1.0)),
                                        (-0.08, -0.3, 2.86, 0.12, (1.4, 0.6, 0.6)), (0.2, -0.28, 2.84, 0.11, (1.2, 0.6, 0.7)), (0.05, 0.05, 3.12, 0.13, (1.4, 1, 0.6)))):
        sphere(f'g_hair{i}', r, HAIR, (x, y, z), scale=s, parent=root, seg=24)
    # left arm: hand on back of head
    sh_l = (-0.55, 0.05, 1.95); el_l = (-0.75, 0.2, 2.45); ha_l = (-0.35, 0.15, 2.85)
    limb('g_uarmL', sh_l, el_l, 0.16, HOOD, parent=root); limb('g_farmL', el_l, ha_l, 0.13, HOOD, parent=root)
    sphere('g_handL', 0.11, SKIN, ha_l, parent=root, seg=16)
    # right arm: pointing at the house
    sh_r = (0.55, 0.0, 1.95); el_r = (1.05, -0.25, 2.05); ha_r = (1.55, -0.45, 2.15)
    limb('g_uarmR', sh_r, el_r, 0.16, HOOD, parent=root); limb('g_farmR', el_r, ha_r, 0.13, HOOD, parent=root)
    sphere('g_handR', 0.1, SKIN, ha_r, scale=(1.2, 0.9, 0.8), parent=root, seg=16)
    limb('g_finger', ha_r, (ha_r[0] + 0.22, ha_r[1] - 0.06, ha_r[2] + 0.02), 0.035, SKIN, parent=root)
    # legs (seated, knees forward, sprawled)
    for sx, kx, fx in ((-1, -0.5, -0.75), (1, 0.45, 0.85)):
        hip = (sx * 0.25, -0.1, 1.15); knee = (kx, -0.95, 1.15); foot = (fx, -1.2, 0.2)
        limb(f'g_thigh{sx}', hip, knee, 0.21, PANTS, parent=root)
        limb(f'g_shin{sx}', knee, foot, 0.18, PANTS, parent=root)
        sh = empty(f'g_shoe{sx}', (foot[0], foot[1] - 0.12, 0.12), parent=root)
        rbox(f'g_sh{sx}', (0.34, 0.6, 0.22), RED, (0, 0, 0.0), bevel=0.1, parent=sh)
        rbox(f'g_sole{sx}', (0.36, 0.62, 0.08), WHITE, (0, 0, -0.1), bevel=0.03, parent=sh)
        rbox(f'g_toe{sx}', (0.3, 0.2, 0.12), WHITE, (0, -0.22, 0.02), bevel=0.05, parent=sh)
        rbox(f'g_swoosh{sx}', (0.36, 0.3, 0.06), WHITE, (0, 0.05, 0.03), bevel=0.02, parent=sh)
    sphere('g_hips', 0.5, PANTS, (0, 0.05, 1.12), scale=(1.0, 0.8, 0.5), parent=root, seg=24)
    return root


def guy_rig(loc):
    """The same guy, rigged for animation (owner, 30 Dec: the movement needs life). Returns a dict of pivots:
    root, torso (breathing, lean), head (turn/tilt), eyes (blink: scale z), brows, mouth (open: scale), and for each
    arm sh_L/sh_R (shoulder) and el_L/el_R (elbow). Arms hang along -Z at rest: side raise = shoulder Y rotation
    (left +, right -), forward = negative X; elbow bend in the arm plane = Y rotation (left +, right -)."""
    root = empty('gr', loc)
    # legs, seated (static)
    for sx, kx, fx in ((-1, -0.5, -0.75), (1, 0.45, 0.85)):
        hip = (sx * 0.25, -0.1, 1.15); knee = (kx, -0.95, 1.15); foot = (fx, -1.2, 0.2)
        limb(f'gr_thigh{sx}', hip, knee, 0.21, PANTS, parent=root)
        limb(f'gr_shin{sx}', knee, foot, 0.18, PANTS, parent=root)
        sh = empty(f'gr_shoe{sx}', (foot[0], foot[1] - 0.12, 0.12), parent=root)
        rbox(f'gr_sh{sx}', (0.34, 0.6, 0.22), RED, (0, 0, 0.0), bevel=0.1, parent=sh)
        rbox(f'gr_sole{sx}', (0.36, 0.62, 0.08), WHITE, (0, 0, -0.1), bevel=0.03, parent=sh)
        rbox(f'gr_toe{sx}', (0.3, 0.2, 0.12), WHITE, (0, -0.22, 0.02), bevel=0.05, parent=sh)
        rbox(f'gr_lace{sx}', (0.2, 0.25, 0.04), WHITE, (0, -0.05, 0.12), bevel=0.01, parent=sh)
    sphere('gr_hips', 0.5, PANTS, (0, 0.05, 1.12), scale=(1.0, 0.8, 0.5), parent=root, seg=24)
    # torso pivot at the hips
    T0 = (0, 0.05, 1.15)
    torso = empty('gr_torso', T0, parent=root)
    def P(x, y, z):  # world-ish offsets -> local to torso
        return (x - T0[0], y - T0[1], z - T0[2])
    sphere('gr_torsoM', 0.62, HOOD, P(0, 0.05, 1.65), scale=(1.0, 0.75, 1.15), parent=torso, seg=40)
    torus('gr_hood', 0.34, 0.12, HOOD, P(0, 0.15, 2.28), rot=(D(70), 0, 0), parent=torso)
    for sx in (-1, 1):
        limb(f'gr_str{sx}', P(sx * 0.1, -0.45, 2.05), P(sx * 0.12, -0.52, 1.7), 0.015, WHITE, parent=torso)
        sphere(f'gr_tip{sx}', 0.03, WHITE, P(sx * 0.12, -0.52, 1.68), parent=torso, seg=10)
    rbox('gr_pocket', (0.6, 0.06, 0.28), HOOD, P(0, -0.5, 1.4), bevel=0.06, parent=torso)
    # head pivot at the neck
    H0 = (0, 0.0, 2.25)
    head = empty('gr_head', P(*H0), parent=torso)
    def Q(x, y, z):
        return (x - H0[0], y - H0[1], z - H0[2])
    cyl('gr_neck', 0.13, 0.25, SKIN, Q(0, 0.0, 2.25), parent=head, seg=24)
    sphere('gr_skull', 0.36, SKIN, Q(0, -0.05, 2.62), scale=(0.95, 0.95, 1.08), parent=head, seg=48)
    sphere('gr_jaw', 0.28, SKIN, Q(0, -0.12, 2.47), scale=(0.95, 0.9, 0.8), parent=head, seg=32)
    eyes = empty('gr_eyes', Q(0, -0.37, 2.66), parent=head)
    brows = empty('gr_brows', Q(0, -0.36, 2.79), parent=head)
    for sx in (-1, 1):
        sphere(f'gr_ear{sx}', 0.08, SKIN, Q(sx * 0.35, -0.02, 2.6), scale=(0.5, 0.8, 1.1), parent=head, seg=16)
        sphere(f'gr_eyew{sx}', 0.065, WHITE, (sx * 0.13, 0.01, 0), scale=(1.0, 0.5, 1.2), parent=eyes, seg=16)
        sphere(f'gr_eye{sx}', 0.04, BLACK, (sx * 0.135, -0.02, 0), scale=(1.0, 0.5, 1.2), parent=eyes, seg=16)
        sphere(f'gr_glint{sx}', 0.012, GLOWW, (sx * 0.125, -0.04, 0.02), parent=eyes, seg=8)
        rbox(f'gr_brow{sx}', (0.13, 0.03, 0.03), HAIR, (sx * 0.13, 0, 0), rot=(0, D(-14 * sx), 0), bevel=0.01, parent=brows)
        sphere(f'gr_cheek{sx}', 0.05, M(f'gblush{sx}', '#F08A7A', 0.6), Q(sx * 0.22, -0.32, 2.52), scale=(1.2, 0.3, 0.8), parent=head, seg=12)
    sphere('gr_nose', 0.04, SKIN, Q(0, -0.4, 2.58), scale=(0.8, 0.9, 1.0), parent=head, seg=12)
    mouth = empty('gr_mouth', Q(0, -0.36, 2.43), parent=head)
    sphere('gr_mouthM', 0.09, M('gmouth', '#5A1620', 0.5), (0, 0, 0), scale=(1.1, 0.35, 0.8), parent=mouth, seg=20)
    sphere('gr_tongue', 0.05, PINK, (0, -0.03, -0.03), scale=(1.1, 0.3, 0.6), parent=mouth, seg=12)
    for i, (x, y, z, r, s) in enumerate(((-0.15, 0.0, 2.95, 0.22, (1.2, 1.1, 0.8)), (0.15, -0.02, 2.97, 0.23, (1.2, 1.1, 0.85)), (0.0, -0.22, 2.95, 0.2, (1.5, 0.7, 0.75)),
                                        (-0.32, 0.05, 2.8, 0.15, (0.7, 1.1, 1.2)), (0.32, 0.05, 2.82, 0.15, (0.7, 1.1, 1.2)), (0.0, 0.18, 2.8, 0.3, (1.15, 0.9, 1.0)),
                                        (-0.08, -0.3, 2.86, 0.12, (1.4, 0.6, 0.6)), (0.2, -0.28, 2.84, 0.11, (1.2, 0.6, 0.7)), (0.05, 0.05, 3.12, 0.13, (1.4, 1, 0.6)))):
        sphere(f'gr_hair{i}', r, HAIR, Q(x, y, z), scale=s, parent=head, seg=24)
    rig = {'root': root, 'torso': torso, 'head': head, 'eyes': eyes, 'brows': brows, 'mouth': mouth}
    # arms: shoulder pivot -> upper arm along -Z (0.5) -> elbow pivot -> forearm along -Z (0.45) -> hand
    for side, sx in (('L', -1), ('R', 1)):
        sh = empty(f'gr_sh{side}', P(sx * 0.55, 0.02, 1.95), parent=torso)
        limb(f'gr_uarm{side}', (0, 0, 0), (0, 0, -0.5), 0.16, HOOD, parent=sh)
        el = empty(f'gr_el{side}', (0, 0, -0.5), parent=sh)
        limb(f'gr_farm{side}', (0, 0, 0), (0, 0, -0.42), 0.13, HOOD, parent=el)
        sphere(f'gr_cuff{side}', 0.12, HOOD, (0, 0, -0.42), scale=(1, 1, 0.6), parent=el, seg=16)
        hand = sphere(f'gr_hand{side}', 0.11, SKIN, (0, 0, -0.53), scale=(0.9, 0.8, 1.0), parent=el, seg=16)
        limb(f'gr_thumb{side}', (sx * -0.06, -0.05, -0.5), (sx * -0.1, -0.1, -0.58), 0.03, SKIN, parent=el)
        rig[f'sh_{side}'] = sh; rig[f'el_{side}'] = el
    return rig


def robot(name, loc, s=1.0):
    """White-and-blue cat-eared robot sidekick (robot-sidekick.png)."""
    root = empty(name, loc)
    sphere(f'{name}_head', 0.42 * s, WHITE, (0, 0, 0.75 * s), scale=(1.15, 1.0, 0.9), parent=root, seg=40)
    sphere(f'{name}_visor', 0.36 * s, BLACK, (0, -0.2 * s, 0.75 * s), scale=(1.1, 0.75, 0.75), parent=root, seg=40)
    for sx in (-1, 1):
        cone(f'{name}_ear{sx}', 0.14 * s, 0.02 * s, 0.28 * s, BLUE, (sx * 0.3 * s, 0, 1.1 * s), rot=(0, D(18 * sx), 0), parent=root, seg=4)
        cyl(f'{name}_phone{sx}', 0.12 * s, 0.1 * s, BLUE, (sx * 0.48 * s, 0, 0.75 * s), rot=(0, D(90), 0), parent=root, seg=24)
        # happy closed eyes: half rings
        e = torus(f'{name}_eye{sx}', 0.07 * s, 0.018 * s, GLOWW, (sx * 0.14 * s, -0.47 * s, 0.8 * s), rot=(D(90), 0, 0), parent=root, seg=24)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(e.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.005], context='VERTS'); bm.to_mesh(e.data); bm.free()
    sphere(f'{name}_tongue', 0.05 * s, PINK, (0, -0.47 * s, 0.66 * s), scale=(1.0, 0.4, 0.7), parent=root, seg=12)
    sphere(f'{name}_body', 0.3 * s, WHITE, (0, 0, 0.25 * s), scale=(0.95, 0.85, 1.0), parent=root, seg=32)
    torus(f'{name}_core', 0.09 * s, 0.025 * s, GLOW, (0, -0.25 * s, 0.28 * s), rot=(D(90), 0, 0), parent=root)
    for sx in (-1, 1):
        limb(f'{name}_arm{sx}', (sx * 0.25 * s, 0, 0.38 * s), (sx * 0.55 * s, -0.05 * s, 0.6 * s), 0.07 * s, WHITE, parent=root)
        sphere(f'{name}_hand{sx}', 0.1 * s, BLUE, (sx * 0.6 * s, -0.05 * s, 0.65 * s), parent=root, seg=16)
        limb(f'{name}_leg{sx}', (sx * 0.12 * s, 0, 0.05 * s), (sx * 0.14 * s, -0.02 * s, -0.2 * s), 0.08 * s, BLUE, parent=root)
    return root


def holo_house(name, loc, s=1.0, explode=0.0):
    """Modern white house with blue glass, orange wood panels, hedges and palms on a glowing plate (house-assembly.png)."""
    root = empty(name, loc)
    cyl(f'{name}_plate', 1.1 * s, 0.06 * s, GLASS, (0, 0, 0.03 * s), parent=root, seg=48)
    torus(f'{name}_ring', 1.12 * s, 0.025 * s, GLOW, (0, 0, 0.06 * s), parent=root, seg=64)
    torus(f'{name}_ring2', 1.35 * s, 0.012 * s, GLOW, (0, 0, 0.02 * s), parent=root, seg=64)
    rbox(f'{name}_lawn', (1.6 * s, 1.3 * s, 0.06 * s), GREEN, (0, 0, 0.1 * s), bevel=0.02, parent=root)
    _ = None
    levels = [(1.2, 0.85, 0.42, 0.35), (1.05, 0.8, 0.4, 0.8), (0.8, 0.65, 0.36, 1.22)]
    for i, (w, d, h, z) in enumerate(levels):
        lv = empty(f'{name}_lv{i}', (0, 0, (z + explode * (i + 1) * 0.35) * s), parent=root)
        rbox(f'{name}_box{i}', (w * s, d * s, h * s), WHITE, (0, 0, 0), bevel=0.02, parent=lv)
        rbox(f'{name}_slab{i}', ((w + 0.12) * s, (d + 0.12) * s, 0.06 * s), WHITE, (0, 0, h / 2 * s + 0.03 * s), bevel=0.01, parent=lv)
        rbox(f'{name}_glass{i}', (w * 0.55 * s, 0.02 * s, h * 0.7 * s), GLASS, (-w * 0.12 * s, -d / 2 * s - 0.01 * s, 0), bevel=0.0, parent=lv)
        rbox(f'{name}_wood{i}', (w * 0.18 * s, 0.03 * s, h * 0.85 * s), WOOD, (w * 0.3 * s, -d / 2 * s - 0.01 * s, 0), bevel=0.0, parent=lv)
        rbox(f'{name}_rail{i}', (w * 0.6 * s, 0.02 * s, 0.1 * s), GLASS, (-w * 0.1 * s, -d / 2 * s - 0.08 * s, -h * 0.3 * s), bevel=0.0, parent=lv)
    root.parent_type = 'OBJECT'
    for i, (x, y) in enumerate(((-0.65, -0.5), (0.6, -0.5), (-0.65, 0.45), (0.7, 0.4))):
        sphere(f'{name}_hedge{i}', 0.14 * s, GREEN, (x * s, y * s, 0.18 * s), scale=(1.4, 1, 0.8), parent=root, seg=16)
    for i, x in enumerate((-0.75, 0.75)):
        limb(f'{name}_palm{i}', (x * s, -0.2 * s, 0.12 * s), (x * s * 1.05, -0.22 * s, 0.95 * s), 0.025 * s, WOOD, parent=root)
        for k in range(6):
            a = k * 1.05
            lf = sphere(f'{name}_pl{i}{k}', 0.16 * s, TEAL, (x * s * 1.05 + 0.13 * s * math.cos(a), -0.22 * s + 0.13 * s * math.sin(a), 0.95 * s), scale=(1.0, 0.25, 0.08), parent=root, seg=12)
            lf.rotation_euler = (0, D(-20), a)
    # floating blocks (building in progress)
    for i, (x, y, z, w) in enumerate(((-0.5, -0.1, 2.0, 0.3), (0.45, 0.1, 2.2, 0.25), (0.05, -0.3, 2.45, 0.4), (-0.7, 0.2, 1.7, 0.2), (0.75, -0.2, 1.8, 0.22))):
        c = (WHITE, GLASS, WHITE, WOOD, GLASS)[i]
        rbox(f'{name}_fb{i}', (w * s, w * 0.8 * s, w * 0.6 * s), c, (x * s, y * s, z * s), rot=(D(10 * i), D(-8 * i), D(15 * i)), bevel=0.02, parent=root)
    for k in range(3):
        torus(f'{name}_swirl{k}', (0.95 + 0.12 * k) * s, 0.008 * s, GLOWW, (0, 0, (0.6 + 0.45 * k) * s), rot=(D(8 * k - 5), D(6), 0), parent=root, seg=64)
    return root


def bird(name, loc, s=1.0):
    root = empty(name, loc)
    sphere(f'{name}_b', 0.5 * s, BLUE2, (0, 0, 0.5 * s), scale=(1.0, 0.9, 0.95), parent=root, seg=40)
    sphere(f'{name}_belly', 0.42 * s, WHITE, (0, -0.15 * s, 0.42 * s), scale=(0.9, 0.7, 0.85), parent=root, seg=32)
    for sx in (-1, 1):
        w = sphere(f'{name}_w{sx}', 0.25 * s, BLUE, (sx * 0.5 * s, 0, 0.6 * s), scale=(0.5, 0.9, 1.0), parent=root, seg=20)
        w.rotation_euler = (0, D(-40 * sx), 0)
        e = torus(f'{name}_eye{sx}', 0.06 * s, 0.016 * s, BLACK, (sx * 0.16 * s, -0.43 * s, 0.68 * s), rot=(D(90), 0, 0), parent=root, seg=20)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(e.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.005], context='VERTS'); bm.to_mesh(e.data); bm.free()
        cone(f'{name}_leg{sx}', 0.03 * s, 0.03 * s, 0.15 * s, ORANGE, (sx * 0.15 * s, 0, 0.05 * s), parent=root, seg=8)
        rbox(f'{name}_foot{sx}', (0.16 * s, 0.14 * s, 0.03 * s), ORANGE, (sx * 0.15 * s, -0.05 * s, -0.02 * s), bevel=0.01, parent=root)
    cone(f'{name}_beak', 0.1 * s, 0.0, 0.18 * s, ORANGE, (0, -0.5 * s, 0.55 * s), rot=(D(90), 0, 0), parent=root, seg=12)
    sphere(f'{name}_mouth', 0.06 * s, PINK, (0, -0.47 * s, 0.5 * s), scale=(1, 0.4, 0.6), parent=root, seg=12)
    for k in range(3):
        cone(f'{name}_tuft{k}', 0.06 * s, 0.0, 0.22 * s, BLUE, ((k - 1) * 0.08 * s, 0, 0.98 * s), rot=(D(-15), D((k - 1) * 25), 0), parent=root, seg=8)
    return root


def monster(name, loc, s=1.0):
    root = empty(name, loc)
    sphere(f'{name}_b', 0.48 * s, M('mon', '#6E9CF5', 0.6), (0, 0, 0.55 * s), scale=(0.95, 0.85, 1.1), parent=root, seg=40)
    sphere(f'{name}_ew', 0.2 * s, WHITE, (0, -0.33 * s, 0.75 * s), scale=(1, 0.5, 1), parent=root, seg=24)
    sphere(f'{name}_ep', 0.11 * s, NAVY, (0, -0.42 * s, 0.75 * s), scale=(1, 0.5, 1), parent=root, seg=16)
    sphere(f'{name}_mouth', 0.14 * s, M('monm', '#2A1340'), (0, -0.38 * s, 0.42 * s), scale=(1.2, 0.4, 0.7), parent=root, seg=16)
    sphere(f'{name}_tg', 0.08 * s, PINK, (0, -0.42 * s, 0.38 * s), scale=(1.2, 0.4, 0.5), parent=root, seg=12)
    for sx in (-1, 1):
        cone(f'{name}_horn{sx}', 0.09 * s, 0.03 * s, 0.2 * s, BLUE, (sx * 0.28 * s, 0, 1.08 * s), rot=(0, D(25 * sx), 0), parent=root, seg=12)
        limb(f'{name}_arm{sx}', (sx * 0.4 * s, 0, 0.6 * s), (sx * 0.7 * s, -0.05 * s, 0.95 * s), 0.08 * s, M('mon2', '#6E9CF5', 0.6), parent=root)
        sphere(f'{name}_ft{sx}', 0.14 * s, M('mon3', '#5A86E8', 0.6), (sx * 0.2 * s, -0.05 * s, 0.07 * s), scale=(1, 1.2, 0.6), parent=root, seg=16)
    for i in range(5):   # spots
        sphere(f'{name}_sp{i}', 0.05 * s, M(f'spot{i}', '#4E7BDD', 0.6), (0.3 * s * math.cos(i * 1.3) * 0.9, 0.3 * s * math.sin(i * 1.3) * 0.5 + 0.1 * s, 0.4 * s + 0.12 * s * (i % 3)), parent=root, seg=10)
    return root


def printer(name, loc, s=1.0):
    root = empty(name, loc)
    rbox(f'{name}_base', (1.5 * s, 1.2 * s, 0.3 * s), WHITE, (0, 0, 0.15 * s), bevel=0.06, parent=root)
    rbox(f'{name}_top', (1.5 * s, 1.2 * s, 0.3 * s), WHITE, (0, 0, 1.6 * s), bevel=0.06, parent=root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(f'{name}_post{sx}{sy}', (0.1 * s, 0.1 * s, 1.2 * s), WHITE, (sx * 0.7 * s, sy * 0.55 * s, 0.9 * s), bevel=0.02, parent=root)
    rbox(f'{name}_bed', (1.1 * s, 0.9 * s, 0.05 * s), BLUE, (0, 0, 0.42 * s), bevel=0.01, parent=root)
    rbox(f'{name}_rail', (1.35 * s, 0.06 * s, 0.06 * s), NAVY, (0, 0, 1.25 * s), bevel=0.01, parent=root)
    rbox(f'{name}_head', (0.25 * s, 0.25 * s, 0.25 * s), BLUE, (0, 0, 1.13 * s), bevel=0.03, parent=root)
    cone(f'{name}_nozzle', 0.05 * s, 0.01 * s, 0.1 * s, GREY, (0, 0, 0.96 * s), rot=(D(180), 0, 0), parent=root, seg=12)
    rbox(f'{name}_scr', (0.35 * s, 0.02 * s, 0.14 * s), SCREEN, (-0.4 * s, -0.61 * s, 1.62 * s), bevel=0.01, parent=root)
    cyl(f'{name}_knob', 0.07 * s, 0.04 * s, BLUE, (0.1 * s, -0.62 * s, 1.62 * s), rot=(D(90), 0, 0), parent=root, seg=16)
    torus(f'{name}_spool', 0.28 * s, 0.1 * s, BLUE, (0.2 * s, 0.2 * s, 2.0 * s), rot=(D(90), 0, D(90)), parent=root)
    limb(f'{name}_fil', (0.0 * s, 0.2 * s, 2.0 * s), (-0.1 * s, 0, 1.3 * s), 0.01 * s, ORANGE, parent=root)
    # the printed orange house
    h = empty(f'{name}_ph', (0, 0, 0.45 * s), parent=root)
    rbox(f'{name}_phb', (0.35 * s, 0.3 * s, 0.25 * s), ORANGE, (0, 0, 0.125 * s), bevel=0.02, parent=h)
    for sx in (-1, 1):
        rbox(f'{name}_phr{sx}', (0.22 * s, 0.34 * s, 0.03 * s), ORANGE, (sx * 0.09 * s, 0, 0.31 * s), rot=(0, D(38 * sx), 0), bevel=0.01, parent=h)
    rbox(f'{name}_phd', (0.08 * s, 0.01 * s, 0.13 * s), M('door', '#B8540A'), (0, -0.155 * s, 0.07 * s), bevel=0.0, parent=h)
    return root


# ---- lights: warm sun through the window (casts blind streaks), soft cool fill, rim
sund = bpy.data.lights.new('sun', 'SUN'); sund.energy = 4.5; sund.angle = D(1.5); sund.color = hexrgb('#FFF1DC')[:3]
sun = _link(bpy.data.objects.new('sun', sund)); sun.rotation_euler = (D(62), D(0), D(145))
fd = bpy.data.lights.new('fill', 'AREA'); fd.energy = 900; fd.size = 8; fd.color = hexrgb('#DDE8FF')[:3]
f = _link(bpy.data.objects.new('fill', fd)); f.location = (-4, -9, 6); f.rotation_euler = (D(60), 0, D(-25))

# ================= HERO SHOT (x = 0)
room(0)
desk(0.6, 1.2)
chair(-0.45, 0.35)
guy((-0.45, 0.35, 0.0))
holo_house('holo', (1.95, 1.15, 1.56), s=0.85, explode=0.35)
robot('robo', (0.6, 0.7, 3.3), s=0.75)

cam = camera(lens=36)
cam_key(cam, 0, (0.55, -8.6, 2.9), (0.55, 0.9, 2.05))
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 9.0; cam.data.dof.aperture_fstop = 5.6
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sc.frame_set(1)
sc.render.filepath = os.path.join(HERE, 'out/hero.png'); bpy.ops.render.render(write_still=True)

# ================= CAST LINEUP (x = 40)
X = 40
rbox('l_floor', (16, 14, 0.1), FLOOR, (X, 0, -0.05), bevel=0.0)
rbox('l_wall', (16, 0.2, 9), WALL, (X, 3.0, 4.5), bevel=0.0)
rbox('l_table', (6.4, 2.2, 0.12), WHITE, (X, 0.6, 1.0), bevel=0.04)
rbox('l_tablefront', (6.4, 0.1, 1.0), WHITE, (X, -0.5, 0.5), bevel=0.02)
bird('bird', (X - 1.65, 0.3, 1.06), 0.8)
printer('printer', (X, 0.7, 1.06), 0.85)
monster('mon', (X + 1.7, 0.3, 1.06), 0.8)
robot('robo2', (X + 1.25, 1.2, 2.65), 0.5)
plant('l_plant', (X - 3.0, 1.3, 1.06), 0.9)
for i in range(4):
    rbox(f'l_book{i}', (0.14, 0.45, 0.6 - 0.06 * i), (BLUE, WHITE, BLUE2, ORANGE)[i], (X - 2.4 + 0.16 * i, 2.75, 3.2 + (0.6 - 0.06 * i) / 2), bevel=0.015)
rbox('l_shelf', (2.0, 0.5, 0.08), WHITE, (X - 2.0, 2.75, 3.16), bevel=0.02)
cam_key(cam, 0, (X, -6.2, 2.3), (X, 0.6, 1.75))
cam.data.dof.focus_distance = 8.6
sc.render.filepath = os.path.join(HERE, 'out/cast.png'); bpy.ops.render.render(write_still=True)
