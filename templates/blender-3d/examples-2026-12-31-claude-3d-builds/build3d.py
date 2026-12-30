"""Blender build v2: Doodle to 3D. Claude 3D Builds (made 30 Dec for Thu 31 Dec 2026).
v2 (owner, 30 Dec: "the movements don't look good, no life, no flow"): every frame rendered, eased Bezier motion,
anticipation/overshoot/settle, overlapping timing, idle life (breathing, blinking, hover, sway), arcs, handheld camera,
and a rigged guy (lib: references/2026-12-31-claude-3d-builds/models.py guy_rig; motion helpers: lib_anim.py)."""
import sys, json, math, os, random
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']
os.environ.setdefault('SAMPLES', '7')
os.environ.setdefault('RES', '540x960')
src = open('/home/claude/60-second-guru-videos/references/2026-12-31-claude-3d-builds/models.py').read()
src = src.split('# ================= HERO SHOT')[0].replace('sc = reset(3.0,', 'sc = reset(DUR,')
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", "")
exec(compile(src, 'models_lib', 'exec'), globals())
from lib3d import _finish, _link  # noqa
import lib_anim as A
random.seed(5)


def T(scene, word=None, nth=0):
    s = SC[scene]
    if word is None:
        return s['start']
    hits = [w for w in s['words'] if w['text'].lower().strip('.,?!\'') == word.lower()]
    return s['start'] + hits[nth]['start']


def END(scene):
    return SC[scene]['start'] + SC[scene]['dur']


sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
sc.cycles.transparent_max_bounces = 10
sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
FLOOR.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.14
O = bpy.data.objects
R = math.radians

cam = camera(lens=36)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
C = A.Cam(cam)


def focus(t, d):
    cam.data.dof.focus_distance = d; cam.data.dof.keyframe_insert('focus_distance', frame=A.F(t))


SPK = sphere('SPARK', 0.025, GLOWW, (-999, -999, -50), seg=8)


def sparkles(tag, c, Rr, n, t0, t1):
    """Instanced sparkles that spiral up around a centre (GPU instancing)."""
    for i in range(n):
        o = _link(bpy.data.objects.new(f'{tag}{i}', SPK.data))
        r = random.uniform(0.4, Rr); a0 = random.uniform(0, 6.28); z0 = c[2] + random.uniform(0.0, 0.8)
        visible(o, t0, t1)
        for k in range(5):
            t = t0 + (t1 - t0) * k / 4; a = a0 + k * 0.9
            A.loc(o, t, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z0 + k * 0.35))


def haze(tag, x, y, w=10, h=7, z=3.5):
    m = bpy.data.materials.new(f'{tag}m'); m.use_nodes = True
    g = m.node_tree; out = g.nodes['Material Output']; g.nodes.remove(g.nodes['Principled BSDF'])
    em = g.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexrgb('#FFFFFF'); em.inputs['Strength'].default_value = 0.6
    tr = g.nodes.new('ShaderNodeBsdfTransparent'); mx = g.nodes.new('ShaderNodeMixShader')
    tc = g.nodes.new('ShaderNodeTexCoord'); gr = g.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = g.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0); mp.inputs['Scale'].default_value = (2, 2, 2)
    g.links.new(tc.outputs['Generated'], mp.inputs['Vector']); g.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['To Max'].default_value = 0.12
    g.links.new(gr.outputs['Fac'], mr.inputs['Value']); g.links.new(mr.outputs['Result'], mx.inputs['Fac'])
    g.links.new(tr.outputs[0], mx.inputs[1]); g.links.new(em.outputs[0], mx.inputs[2]); g.links.new(mx.outputs[0], out.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object; o.name = tag; o.scale = (w, h, 1); o.rotation_euler = (R(90), 0, R(20)); o.location = (x, y, z)
    o.data.materials.append(m); o.visible_shadow = False


def house(name, loc_, s, t_floors=None, t_hidden_until=None):
    """holo_house with life: rings rotate, blocks orbit, floors fly in on arcs (staggered) if t_floors is given."""
    h = holo_house(name, loc_, s=s, explode=0.0)
    for k in range(3):
        rg = O[f'{name}_swirl{k}']
        A.spin_forever(rg, 0, DUR, axis=2, turns=(1.2 + 0.5 * k) * (1 if k % 2 else -1))
    for i in range(5):
        b = O[f'{name}_fb{i}']
        bx, by, bz = tuple(b.location)
        rr = math.hypot(bx, by) + 0.25 * s; ph = math.atan2(by, bx)
        A.orbit(b, (0, 0), rr, bz, 0, DUR, turns=0.35 * (1 if i % 2 else -1), phase=ph, step=0.5, bob=0.06 * s)
        A.spin_forever(b, 0, DUR, axis=(i % 3), turns=0.6)
    if t_floors:
        dirs = [(-2.2, -0.6, 1.4), (2.2, -0.4, 1.8), (0.3, -0.8, 2.6)]
        for i, t in enumerate(t_floors):
            lv = O[f'{name}_lv{i}']
            z = lv.location.z
            visible(lv, t - 0.32)
            p0 = (dirs[i][0] * s, dirs[i][1] * s, z + dirs[i][2] * s)
            lv.rotation_euler = (0, 0, 0)
            A.fly_arc(lv, t - 0.32, t, p0, (0, 0, z), lift=0.5 * s, spin=(R(20), R(-15), R(90 * (1 if i % 2 else -1))))
    return h


def wings(bird_name, t0, t1, period=0.12, amp=40, rest=-40):
    for sx in (-1, 1):
        w = O[f'{bird_name}_w{sx}']
        t = t0; k = 0
        while t < t1:
            A.rot(w, t, (0, R((-amp - 20 if k % 2 else amp - 20) * sx), 0)); t += period; k += 1
        A.rot(w, t1, (0, R(rest * sx), 0))


def pose(rig, t, **kw):
    """Key a set of pivot rotations (degrees) on the rig at time t: name=(x, y, z)."""
    for k, v in kw.items():
        A.rot(rig[k], t, (R(v[0]), R(v[1]), R(v[2])))


ZONE = {'hero': 0, 'what': 40, 'test': 80, 'build': 120, 'print': 160}

# ================================================================ HERO ROOM (hook + ending)
room(0); desk(0.6, 1.2)
chairO = chair(-0.45, 0.35)
G = guy_rig((-0.45, 0.35, 0.0))
haze('hz0', 2.4, 2.6)
rbox('doodle', (0.6, 0.45, 0.01), M('paper', '#FFFFFF', emit=0.2), (1.2, 0.85, 1.56), rot=(0, 0, R(-10)), bevel=0.0)
pglow = rbox('doodleglow', (0.62, 0.47, 0.012), GLOW, (1.2, 0.85, 1.565), rot=(0, 0, R(-10)), bevel=0.0)
visible(pglow, 0.0, 0.3)
tcl = T('hook', 'just'); tdoodle = T('hook', 'doodle'); tn = T('ending')
HH = house('hh', (1.95, 1.15, 1.56), 0.85, t_floors=[0.16, 0.34, 0.52])
sparkles('spH', (1.95, 1.15, 1.6), 1.2, 40, 0.1, END('hook'))
# --- the guy: relaxed -> anticipation -> SURPRISE (jolts back, arms fly up) -> hand on head + points -> looks at robot -> back to house
rel = dict(sh_L=(-35, 8, 0), el_L=(-55, 0, 0), sh_R=(-35, -8, 0), el_R=(-55, 0, 0), torso=(-6, 0, 0), head=(-4, 0, 0))
pose(G, 0, **rel)
pose(G, 0.1, sh_L=(-30, 12, 0), sh_R=(-30, -12, 0), torso=(-10, 0, 0), head=(-8, 0, 0))                     # anticipation (leans in)
pose(G, 0.3, sh_L=(-10, 120, 0), el_L=(0, 35, 0), sh_R=(-10, -120, 0), el_R=(0, -35, 0), torso=(9, 0, 3), head=(10, 0, 0))   # surprise
pose(G, 0.62, sh_L=(-15, 140, 0), el_L=(0, 120, 0), sh_R=(-24, -92, 0), el_R=(0, -4, 0), torso=(5, 0, -2), head=(6, 0, 12))  # overshoot
pose(G, 0.85, sh_L=(-15, 130, 0), el_L=(0, 113, 0), sh_R=(-20, -82, 0), el_R=(0, -8, 0), torso=(4, 0, 0), head=(3, 0, 10))   # settle
pose(G, tcl - 0.25, head=(3, 0, 10))
pose(G, tcl + 0.15, head=(14, 0, 28), torso=(3, 0, 6))                      # looks up at the robot
pose(G, tdoodle - 0.1, head=(12, 0, 26))
pose(G, tdoodle + 0.25, head=(2, 0, 14), torso=(4, 0, 0))                   # back to the house
pose(G, END('hook') - 0.3, sh_R=(-22, -86, 0))
A.scl(G['mouth'], 0, (0.6, 0.6, 0.4)); A.scl(G['mouth'], 0.28, (1.2, 1.2, 1.5)); A.scl(G['mouth'], 1.2, (1.0, 1.0, 1.1))
A.loc(G['brows'], 0, G['brows'].location[:])
b0 = tuple(G['brows'].location); A.loc(G['brows'], 0.28, (b0[0], b0[1], b0[2] + 0.05)); A.loc(G['brows'], 1.6, (b0[0], b0[1], b0[2] + 0.025))
# chair + guy roll back a little on the surprise
for o in (G['root'], chairO):
    x0, y0, z0 = tuple(o.location)
    A.loc(o, 0.12, (x0, y0, z0)); A.loc(o, 0.45, (x0 - 0.05, y0 + 0.22, z0)); A.loc(o, 0.8, (x0 - 0.04, y0 + 0.18, z0))
A.blink(G['eyes'], 0.9, END('hook'), every=2.2)
A.breathe(G['torso'], 1.0, END('hook'), period=1.5, amt=0.02)
# robot flies in on an arc, spinning, then hovers
R1f = empty('robo_fly', (2.9, 0.4, 5.2)); R1 = robot('robo', (0, 0, 0), s=0.75); R1.parent = R1f
visible(R1f, tcl - 0.2)
A.fly_arc(R1f, tcl - 0.2, tcl + 0.35, (2.9, 0.4, 5.2), (0.6, 0.7, 3.3), lift=0.4, spin=(0, 0, R(-300)))
A.hover(R1, tcl + 0.4, DUR, amp=0.06, period=1.2, tilt=6)
C.pose(0, (0.55, -6.6, 2.6), (0.6, 1.0, 2.15)); focus(0, 7.2)
C.pose(2.3, (0.62, -6.25, 2.62), (0.66, 1.0, 2.2))
C.pose(END('hook') - 0.05, (0.8, -5.8, 2.55), (0.78, 1.0, 2.15))

# ================================================================ WHAT: the house builds itself on a desk; robot helps
x = ZONE['what']; t0 = T('what')
room(x)
rbox('w_desk', (4.4, 2.0, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('w_deskfront', (4.4, 0.08, 1.5), BLUE2, (x, -0.1, 0.75), bevel=0.02)
lp = empty('w_laptop', (x - 0.95, 1.1, 1.56)); lp.rotation_euler = (0, 0, R(25))
rbox('w_lpb', (1.0, 0.7, 0.05), NAVY, (0, 0, 0.025), bevel=0.02, parent=lp)
hg = empty('w_lph', (0, 0.35, 0.05), parent=lp); hg.rotation_euler = (R(-105), 0, 0)
rbox('w_lpl', (1.0, 0.05, 0.7), NAVY, (0, 0, 0.35), bevel=0.02, parent=hg)
scrm = M('wscr', '#5C9BFF', emit=1.4)
rbox('w_lps', (0.9, 0.01, 0.6), scrm, (0, -0.03, 0.35), bevel=0.0, parent=hg)
tdesc = T('what', 'describe'); tsk = T('what', 'sketch'); tbuilds = T('what', 'builds', 1)
for t, e in ((t0, 1.4), (tdesc, 1.4), (tdesc + 0.15, 4.0), (tdesc + 0.5, 1.4), (tbuilds, 1.4), (tbuilds + 0.12, 4.0), (tbuilds + 0.45, 1.4)):
    key_emit(scrm, t, e)
ghostm = bpy.data.materials.new('ghost'); ghostm.use_nodes = True
_gp = ghostm.node_tree.nodes['Principled BSDF']; _gp.inputs['Base Color'].default_value = hexrgb('#7FD3FF'); _gp.inputs['Alpha'].default_value = 0.28
_gp.inputs['Emission Color'].default_value = hexrgb('#7FD3FF'); _gp.inputs['Emission Strength'].default_value = 0.8
for i, (w, d, h, z) in enumerate([(1.2, 0.85, 0.42, 0.35), (1.05, 0.8, 0.4, 0.8), (0.8, 0.65, 0.36, 1.22)]):
    gb = rbox(f'w_ghost{i}', (w * 1.05, d * 1.05, h * 1.05), ghostm, (x + 0.35, 0.95, 1.56 + z * 1.05), bevel=0.02)
    visible(gb, t0, tbuilds + 0.05 + 0.18 * i)
    A.pop_in(gb, t0 + 0.12 * i + 0.05, 1.0, dur=0.4)
    A.scl(gb, tbuilds + 0.18 * i - 0.1, 1.0); A.scl(gb, tbuilds + 0.18 * i + 0.05, 1.08)
for t, e in ((t0, 0.8), (tdesc, 0.8), (tdesc + 0.2, 2.5), (tdesc + 0.6, 0.8), (tsk, 0.8), (tsk + 0.2, 2.0), (tsk + 0.6, 0.8)):
    key_emit(ghostm, t, e)
H2 = house('h2', (x + 0.35, 0.95, 1.56), 1.05, t_floors=[tbuilds + 0.05, tbuilds + 0.23, tbuilds + 0.41])
A.rot(H2, t0, (0, 0, R(-25))); A.rot(H2, END('what'), (0, 0, R(35)))
sparkles('spW', (x + 0.35, 0.95, 1.6), 1.3, 45, t0, END('what'))
# chat bubble pops out of the laptop on "describe", wobbles, then floats away
bub = empty('w_bubble', (x - 0.8, 0.7, 2.55))
rbox('w_bub', (0.7, 0.08, 0.36), WHITE, (0, 0, 0), bevel=0.1, parent=bub)
cone('w_bubtail', 0.08, 0.0, 0.16, WHITE, (-0.18, 0, -0.22), rot=(R(180), 0, R(20)), parent=bub, seg=8)
dots = []
for k in range(3):
    dots.append(sphere(f'w_dot{k}', 0.045, BLUE, (-0.16 + 0.16 * k, -0.05, 0), parent=bub, seg=12))
visible(bub, tdesc - 0.05, tsk - 0.2)
A.pop_in(bub, tdesc - 0.05, 1.0, dur=0.35)
for k, dt in enumerate((0, 0.12, 0.24)):          # typing dots bounce in sequence
    d = dots[k]; z0 = d.location.z
    tt = tdesc + 0.3 + dt
    while tt < tsk - 0.3:
        A.loc(d, tt, (d.location.x, d.location.y, z0)); A.loc(d, tt + 0.15, (d.location.x, d.location.y, z0 + 0.06)); tt += 0.5
A.rot(bub, tdesc + 0.3, (0, R(-4), 0)); A.rot(bub, tdesc + 0.9, (0, R(4), 0)); A.rot(bub, tdesc + 1.5, (0, R(-3), 0))
# the photo of a sketch flies up from the desk, sways, then gets sucked into the house
sk = rbox('w_sketch', (0.8, 0.02, 0.64), M('sketchp', '#FFFFFF', emit=0.3), (x - 0.3, 0.3, 2.3), bevel=0.0)
for i, (a, b) in enumerate((((-0.15, 0.1), (0.1, 0.15)), ((0.1, 0.15), (0.1, -0.1)), ((-0.15, 0.1), (-0.15, -0.1)), ((-0.15, -0.1), (0.1, -0.1)))):
    limb(f'w_skl{i}', (a[0] * 1.6, -0.02, a[1] * 1.6), (b[0] * 1.6, -0.02, b[1] * 1.6), 0.012, NAVY, parent=sk)
visible(sk, tsk - 0.45, tbuilds + 0.45)
A.fly_arc(sk, tsk - 0.45, tsk, (x - 0.9, 0.9, 1.6), (x - 0.3, 0.3, 2.3), lift=0.3, spin=(R(60), 0, R(-40)), land_squash=False)
A.rot(sk, tsk + 0.3, (0, R(5), R(4))); A.rot(sk, tsk + 0.8, (0, R(-5), R(-3)))
A.loc(sk, tbuilds - 0.1, (x - 0.3, 0.3, 2.35)); A.loc(sk, tbuilds + 0.4, (x + 0.35, 0.9, 2.0))
A.scl(sk, tbuilds - 0.1, 1.0); A.scl(sk, tbuilds + 0.4, 0.001)
A.rot(sk, tbuilds + 0.4, (R(30), R(90), R(180)))
R2f = empty('robo_w_f', (x + 1.05, 0.55, 1.72)); R2 = robot('robo_w', (0, 0, 0), s=0.5); R2.parent = R2f
A.hover(R2, t0, tbuilds, amp=0.05, period=1.1, tilt=6)
A.rot(R2f, t0, (0, 0, R(25))); A.rot(R2f, tdesc, (0, 0, R(5))); A.rot(R2f, tsk, (0, 0, R(30))); A.rot(R2f, tbuilds, (0, 0, R(-10)))
A.hop(R2f, tbuilds + 0.5, END('what'), every=0.45, h=0.16)
C.pose(t0, (x + 0.1, -4.9, 2.75), (x + 0.15, 1.0, 2.25), cut=True); focus(t0, 5.6)
C.pose(tbuilds, (x + 0.3, -4.5, 2.7), (x + 0.25, 1.0, 2.25))
C.pose(END('what') - 0.05, (x + 0.55, -4.15, 2.65), (x + 0.3, 1.0, 2.3))

# ================================================================ TEST: the bird flies in, lands on the balcony, it bends
x = ZONE['test']; t0 = T('test')
room(x)
rbox('t_desk', (4.4, 2.0, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('t_deskfront', (4.4, 0.08, 1.5), BLUE2, (x, -0.1, 0.75), bevel=0.02)
H3 = house('h3', (x, 0.95, 1.56), 1.25)
tland = T('test', 'it'); tbend = T('test', 'bend'); tsnap = T('test', 'snap'); touch = T('test', 'ouch')
B3f = empty('bird_t_f', (x - 2.6, 0.2, 4.6)); B3 = bird('bird_t', (0, 0, 0), 0.45); B3.parent = B3f
perch = (x - 0.05, 0.4, 1.56 + (0.8 + 0.4 / 2 + 0.06) * 1.25 + 0.02)
A.fly_arc(B3f, t0, tland, (x - 2.6, 0.0, 4.4), perch, lift=0.5, spin=(R(-10), R(-20), R(40)))
wings('bird_t', t0, tland + 0.05, period=0.09, amp=45)
A.breathe(B3, tland + 0.3, tbend, period=1.0, amt=0.04)
A.rot(B3, tland + 0.3, (0, 0, R(15))); A.rot(B3, tland + 0.9, (0, 0, R(-10))); A.rot(B3, tbend - 0.1, (0, 0, 0))
redm = M('stressRed', '#FF2A3A', 0.4, emit=2.2)
redov = rbox('h3_red', ((1.05 + 0.14) * 1.25, (0.8 + 0.14) * 1.25, 0.08 * 1.25), redm, (0, 0, 0.4 / 2 * 1.25 + 0.03 * 1.25), bevel=0.01, parent=O['h3_lv1'])
visible(redov, tbend - 0.05, END('test'))
for t, e in ((tbend - 0.05, 0.5), (tbend + 0.15, 3.0), (tbend + 0.4, 1.6), (tsnap, 1.6), (tsnap + 0.1, 4.0), (tsnap + 0.4, 2.0)):
    key_emit(redm, t, e)
lv1 = O['h3_lv1']
for k, a in enumerate((0, 2.5, -2, 1.5, -1, 0)):                   # gentle bend wobble, eased
    A.rot(lv1, tbend - 0.05 + k * 0.14, (R(a), 0, 0)); A.rot(B3, tbend - 0.05 + k * 0.14, (R(a * 1.6), R(a), 0))
for k, a in enumerate((0, 5, -4.5, 3, -2, 1, 0)):                   # bigger on "snap"
    A.rot(lv1, tsnap - 0.02 + k * 0.1, (R(a), 0, R(a * 0.3)))
A.loc(B3f, tsnap - 0.02, perch); A.loc(B3f, tsnap + 0.1, (perch[0], perch[1], perch[2] + 0.25)); A.loc(B3f, tsnap + 0.32, perch)
wings('bird_t', tsnap - 0.02, tsnap + 0.4, period=0.07, amp=55)
A.rot(B3, touch - 0.15, (0, 0, 0)); A.rot(B3, touch + 0.1, (R(-8), R(10), R(-12)))   # looks at us: "ouch"
A.scl(B3, touch - 0.1, 1.0); A.scl(B3, touch + 0.05, (1.1, 1.1, 0.88)); A.scl(B3, touch + 0.2, 1.0)
sparkles('spT', (x, 0.95, 1.6), 1.4, 30, t0, END('test'))
C.pose(t0, (x + 0.6, -4.6, 3.1), (x + 0.1, 0.95, 2.55), cut=True); focus(t0, 5.4)
C.pose(tbend - 0.2, (x + 0.35, -3.8, 3.05), (x, 0.8, 2.65))
C.pose(END('test') - 0.05, (x + 0.15, -3.3, 3.0), (x - 0.05, 0.6, 2.7))

# ================================================================ BUILD: parts lift out into rows, snap back; then the printer
x = ZONE['build']; t0 = T('build')
room(x)
rbox('b_desk', (5.0, 2.2, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('b_deskfront', (5.0, 0.08, 1.5), BLUE2, (x, -0.2, 0.75), bevel=0.02)
H4 = house('h4', (x, 1.0, 1.56), 1.0)
tparts = T('build', 'parts'); tmake = T('build', 'make'); tfit = T('build', 'fit'); tdl = T('build', 'download')
rows = [(-1.05, 0.7, 2.3), (0.0, 0.7, 3.2), (1.05, 0.7, 2.3)]
for i in range(3):
    lv = O[f'h4_lv{i}']; z0 = lv.location.z
    ta = tparts - 0.15 + 0.12 * i
    tgt = (rows[i][0], rows[i][1] - 0.6, rows[i][2] - 1.56)
    A.loc(lv, ta, (0, 0, z0)); A.rot(lv, ta, (0, 0, 0))
    A.loc(lv, ta + 0.45, tgt); A.rot(lv, ta + 0.45, (R(6), 0, R(22 * (i - 1))))
    # float gently while apart, each turning to show its parts on "how to make each one"
    A.loc(lv, tmake + 0.1 * i, (tgt[0], tgt[1], tgt[2] + 0.08)); A.rot(lv, tmake + 0.1 * i, (R(-4), 0, R(22 * (i - 1) + 25)))
    A.loc(lv, tfit - 0.1 + 0.1 * i, (tgt[0], tgt[1], tgt[2] + 0.02)); A.rot(lv, tfit - 0.1 + 0.1 * i, (0, 0, R(22 * (i - 1))))
    tb = tfit + 0.15 + 0.12 * (2 - i)
    A.loc(lv, tb + 0.3, (0, 0, z0)); A.rot(lv, tb + 0.3, (0, 0, 0))
    A.scl(lv, tb + 0.3, (1.12, 1.12, 0.82)); A.scl(lv, tb + 0.42, (0.96, 0.96, 1.05)); A.scl(lv, tb + 0.55, 1.0)
sparkles('spB', (x, 1.0, 1.6), 1.6, 40, t0, tdl)
C.pose(t0, (x, -5.8, 3.2), (x, 1.0, 2.55), cut=True); focus(t0, 6.6)
C.pose(tfit, (x + 0.15, -5.45, 3.15), (x, 1.0, 2.55))
C.pose(tdl - 0.05, (x + 0.25, -5.3, 3.12), (x, 1.0, 2.55))
# printer zone
x = ZONE['print']
rbox('p_floor', (16, 14, 0.1), FLOOR, (x, 0, -0.05), bevel=0.0)
rbox('p_wall', (16, 0.2, 9), WALL, (x, 3.0, 4.5), bevel=0.0)
rbox('p_table', (6.4, 2.2, 0.12), WHITE, (x, 0.6, 1.0), bevel=0.04)
rbox('p_tablefront', (6.4, 0.1, 1.0), BLUE2, (x, -0.5, 0.5), bevel=0.02)
for i in range(4):
    rbox(f'p_book{i}', (0.14, 0.45, 0.6 - 0.06 * i), (BLUE, WHITE, BLUE2, ORANGE)[i], (x - 2.4 + 0.16 * i, 2.75, 3.2 + (0.6 - 0.06 * i) / 2), bevel=0.015)
rbox('p_shelf', (2.0, 0.5, 0.08), WHITE, (x - 2.0, 2.75, 3.16), bevel=0.02)
plant('p_plant', (x + 2.4, 1.3, 1.06), 0.9)
haze('hzP', x + 1.5, 2.2)
PR = printer('printer', (x, 0.7, 1.06), 0.85)
ph = O['printer_ph']; head = O['printer_head']; noz = O['printer_nozzle']; spool = O['printer_spool']
A.scl(ph, tdl, (1, 1, 0.02)); A.scl(ph, END('build') - 0.4, (1, 1, 1.0))
hx0, hy0 = head.location.x, head.location.y; nx0, ny0 = noz.location.x, noz.location.y
t = tdl; k = 0
while t < DUR:
    dx = 0.1 * math.sin(k * 1.7) * 0.85; dy = 0.08 * math.cos(k * 1.3) * 0.85
    A.loc(head, t, (hx0 + dx, hy0 + dy, head.location.z)); A.loc(noz, t, (nx0 + dx, ny0 + dy, noz.location.z)); t += 0.22; k += 1
A.spin_forever(spool, tdl, DUR, axis=0, turns=1.5)
BBf = empty('bird_p_f', (x - 1.25, 0.0, 1.06)); BB = bird('bird_p', (0, 0, 0), 0.72); BB.parent = BBf
MMf = empty('mon_f', (x + 1.25, 0.0, 1.06)); MM = monster('mon', (0, 0, 0), 0.72); MM.parent = MMf
A.rot(BBf, tdl, (0, 0, R(-20))); A.rot(MMf, tdl, (0, 0, R(20)))
A.hop(BBf, tdl + 0.3, END('build'), every=0.42, h=0.2)
A.hop(MMf, tdl + 0.45, END('build'), every=0.5, h=0.22)
wings('bird_p', tdl + 0.3, END('build'), period=0.11, amp=40)
for k in range(int((END('build') - tdl) / 0.25)):
    A.rot(MM, tdl + k * 0.25, (0, R(8 if k % 2 else -8), 0))
C.pose(tdl, (x, -5.3, 2.35), (x, 0.6, 1.8), cut=True); focus(tdl, 5.9)
C.pose(END('build') - 0.05, (x + 0.25, -4.8, 2.3), (x + 0.05, 0.6, 1.8))

# ================================================================ CATCH: the robot hovers in, plops onto the roof: it holds
x = ZONE['build']; t0 = T('catch')
tholds = T('catch', 'holds'); treal = T('catch', 'real'); tpro = T('catch', 'pro')
R5f = empty('robo_c_f', (x + 1.7, 0.6, 2.4)); R5 = robot('robo_c', (0, 0, 0), s=0.55); R5.parent = R5f
visible(R5f, t0)
roof = (x, 1.0, 1.56 + (1.22 + 0.36 / 2 + 0.06) * 1.0 + 0.02)
A.loc(R5f, t0, (x + 1.7, 0.6, 2.4))
A.loc(R5f, tpro, (x + 1.5, 0.5, 2.55))
A.loc(R5f, tholds - 0.45, (x + 1.3, 0.55, 2.7))
A.loc(R5f, tholds - 0.25, (x + 1.35, 0.55, 2.95))                     # anticipation: rises a little
A.fly_arc(R5f, tholds - 0.25, tholds + 0.15, (x + 1.35, 0.55, 2.95), roof, lift=0.6, spin=(0, 0, R(-360)))
A.hover(R5, t0, tholds - 0.3, amp=0.05, period=1.0, tilt=7)
for i in range(3):
    lv = O[f'h4_lv{i}']
    A.scl(lv, tholds + 0.15, 1.0); A.scl(lv, tholds + 0.25 + 0.04 * i, (1.06, 1.06, 0.9)); A.scl(lv, tholds + 0.45 + 0.04 * i, 1.0)
A.breathe(R5, tholds + 0.5, treal, period=0.9, amt=0.05)
A.loc(R5f, treal - 0.05, roof); A.loc(R5f, treal + 0.25, (roof[0], roof[1], roof[2] + 0.4)); A.loc(R5f, treal + 0.5, roof)
A.rot(R5f, treal - 0.05, (0, 0, 0)); A.rot(R5f, treal + 0.5, (0, 0, R(360)))
A.scl(R5f, treal + 0.5, (1.15, 1.15, 0.8)); A.scl(R5f, treal + 0.62, (0.95, 0.95, 1.05)); A.scl(R5f, treal + 0.75, 1.0)
sparkles('spC', (x, 1.0, 1.6), 1.6, 40, t0, END('catch'))
C.pose(t0, (x - 1.0, -4.8, 3.2), (x - 0.1, 1.0, 2.6), cut=True); focus(t0, 5.7)
C.pose(tholds, (x - 0.5, -4.5, 3.22), (x, 1.0, 2.65))
C.pose(END('catch') - 0.05, (x + 0.1, -4.25, 3.25), (x + 0.05, 1.0, 2.7))

# ================================================================ ENDING: back in the room, everyone celebrates; the guy waves
BEf = empty('bird_e_f', (1.75, -0.7, 0.0)); BE = bird('bird_e', (0, 0, 0), 0.75); BE.parent = BEf
MEf = empty('mon_e_f', (2.75, -0.3, 0.0)); ME = monster('mon_e', (0, 0, 0), 0.72); ME.parent = MEf
for o in (BEf, MEf):
    visible(o, tn)
A.hop(BEf, tn + 0.1, DUR, every=0.45, h=0.18); A.hop(MEf, tn + 0.3, DUR, every=0.52, h=0.2)
wings('bird_e', tn + 0.1, DUR, period=0.12, amp=40)
pose(G, tn - 0.05, sh_L=(-15, 130, 0), el_L=(0, 113, 0), sh_R=(-20, -82, 0), el_R=(0, -8, 0), head=(2, 0, 14), torso=(4, 0, 0))
pose(G, tn + 0.35, sh_L=(-35, 10, 0), el_L=(-60, 0, 0), sh_R=(-10, -150, 0), el_R=(0, -20, 0), head=(4, 0, -6), torso=(2, 0, 0))
t = tn + 0.45; k = 0
while t < DUR:                                                     # waving: forearm swings, head bobs
    A.rot(G['el_R'], t, (0, R(-45 if k % 2 else -5), 0)); A.rot(G['head'], t, (R(4 if k % 2 else 0), 0, R(-6 if k % 2 else -2))); t += 0.28; k += 1
A.scl(G['mouth'], tn, (1.0, 1.0, 1.1)); A.scl(G['mouth'], tn + 0.3, (1.3, 1.0, 0.7))   # big smile
A.blink(G['eyes'], tn, DUR, every=2.0)
A.breathe(G['torso'], tn, DUR, period=1.4, amt=0.02)
C.pose(tn, (0.45, -7.4, 2.7), (0.5, 1.0, 2.15), cut=True); focus(tn, 8.2)
C.pose(DUR, (0.35, -8.1, 2.78), (0.45, 1.0, 2.15))

# ---------------------------------------------------------------- finish: eased curves everywhere, handheld camera
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action and o is not cam:
        for fc in A.fcurves(o):
            for kp in fc.keyframe_points:
                if kp.interpolation == 'BEZIER':
                    kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
for fc in A.fcurves(cam):
    for kp in fc.keyframe_points:
        if kp.interpolation == 'BEZIER':
            kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
C.handheld(strength=0.004, scale=40.0, loc_strength=0.01)

args = sys.argv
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
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe, st_)
