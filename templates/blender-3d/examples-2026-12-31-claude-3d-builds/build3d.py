"""Blender build: Doodle to 3D. Claude 3D Builds (made 30 Dec for Thu 31 Dec 2026).
Look from the owner's references (references/2026-12-31-claude-3d-builds/): clean white + royal blue + orange,
the guy at his desk, the cat-eared robot, a holographic house that builds itself, a chubby bird, a one-eyed monster,
a 3D printer. Models come from that folder's models.py. NO TEXT in 3D."""
import sys, json, math, os, random
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']
os.environ.setdefault('SAMPLES', '8')
os.environ.setdefault('RES', '540x960')
# load the model library (everything in models.py before its own test shots)
src = open('/home/claude/60-second-guru-videos/references/2026-12-31-claude-3d-builds/models.py').read()
src = src.split('# ================= HERO SHOT')[0].replace('sc = reset(3.0,', 'sc = reset(DUR,')
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", "")
exec(compile(src, 'models_lib', 'exec'), globals())
from lib3d import _finish, _link  # noqa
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
# planar reflection: a glossier floor
FLOOR.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.14

O = bpy.data.objects
cam = camera(lens=36)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0


def focus(t, d):
    cam.data.dof.focus_distance = d; cam.data.dof.keyframe_insert('focus_distance', frame=F(t))


def squash(obj, t, base=1.0):
    for dt, s in ((0, 1.0), (0.06, None), (0.14, None), (0.22, None), (0.3, 1.0)):
        pass
    for dt, (a, b) in ((0, (1, 1)), (0.06, (1.18, 0.78)), (0.14, (0.92, 1.1)), (0.22, (1.03, 0.98)), (0.3, (1, 1))):
        key_scale(obj, t + dt, (base * a, base * a, base * b))


def jolt(t, amp=0.08):
    bpy.context.scene.frame_set(F(t))
    base = cam.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        cam.location = (base.x + dx, base.y, base.z + dx * 0.4); cam.keyframe_insert('location', frame=F(t + dt))


def hop(obj, t0, t1, every=0.45, h=0.15):
    z0 = obj.location.z; t = t0; k = 0
    while t < t1:
        key_loc(obj, t, (obj.location.x, obj.location.y, z0)); key_loc(obj, t + every / 2, (obj.location.x, obj.location.y, z0 + h)); t += every; k += 1
    key_loc(obj, t, (obj.location.x, obj.location.y, z0))


def build_house(name, loc, s, t_levels, drop=1.6):
    """holo_house whose three floors drop in at the given times (with a squash) and whose floating blocks spin."""
    h = holo_house(name, loc, s=s, explode=0.0)
    for i, t in enumerate(t_levels):
        lv = O[f'{name}_lv{i}']
        z = lv.location.z
        if t is None:
            continue
        visible(lv, t - 0.02)
        key_loc(lv, t - 0.02, (0, 0, z + drop * s)); key_loc(lv, t + 0.18, (0, 0, z))
        key_scale(lv, t + 0.18, (1.15, 1.15, 0.8)); key_scale(lv, t + 0.3, (0.95, 0.95, 1.06)); key_scale(lv, t + 0.42, (1, 1, 1))
    for i in range(5):
        b = O[f'{name}_fb{i}']
        r0 = tuple(b.rotation_euler)
        key_rot(b, 0, r0); key_rot(b, DUR, (r0[0] + 3, r0[1] + 2, r0[2] + 4))
        z0 = b.location.z
        for k in range(int(DUR / 1.2) + 1):
            key_loc(b, k * 1.2, (b.location.x, b.location.y, z0 + (0.08 * s if k % 2 else 0)))
    return h


# sparkles: one tiny emissive mesh instanced many times (GPU instancing)
SPK = sphere('SPARK', 0.025, GLOWW, (-999, -999, -50), seg=8)


def sparkles(tag, c, R, n, t_on, t_off, zr=(0.2, 2.2)):
    for i in range(n):
        a = random.uniform(0, 6.28); r = random.uniform(0.3, R)
        o = _link(bpy.data.objects.new(f'{tag}{i}', SPK.data))
        p0 = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + random.uniform(*zr))
        o.location = p0; visible(o, t_on, t_off)
        key_loc(o, t_on, p0); key_loc(o, t_off, (p0[0], p0[1], p0[2] + random.uniform(0.3, 0.9)))


def haze(tag, x, y, w=10, h=7, z=3.5):
    """Soft light shaft / depth haze card near the window (fog look)."""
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
    o = bpy.context.active_object; o.name = tag; o.scale = (w, h, 1); o.rotation_euler = (D(90), 0, D(20)); o.location = (x, y, z)
    o.data.materials.append(m); o.visible_shadow = False
    return o


ZONE = {'hero': 0, 'what': 40, 'test': 80, 'build': 120, 'print': 160}

# ================================================================ HERO ROOM (hook + ending)
room(0)
desk(0.6, 1.2)
chair(-0.45, 0.35)
G = guy((-0.45, 0.35, 0.0))
haze('hz0', 2.4, 2.6)
# the doodle: a paper sheet on the desk that glows
paper = rbox('doodle', (0.6, 0.45, 0.01), M('paper', '#FFFFFF', emit=0.2), (1.2, 0.85, 1.56), rot=(0, 0, D(-10)), bevel=0.0)
pglow = rbox('doodleglow', (0.62, 0.47, 0.012), GLOW, (1.2, 0.85, 1.565), rot=(0, 0, D(-10)), bevel=0.0)
visible(pglow, 0.0, 0.35)
tdoodle = T('hook', 'doodle')
HH = build_house('hh', (1.95, 1.15, 1.56), 0.85, [0.12, 0.3, 0.5])
pop(HH, 0.0, 1.0, dur=0.25, overshoot=1.2, from_s=0.3)
key_rot(HH, 0, (0, 0, D(-20))); key_rot(HH, END('hook'), (0, 0, D(25)))
sparkles('spH', (1.95, 1.15, 1.6), 1.2, 40, 0.1, END('hook'))
R1 = robot('robo', (0.6, 0.7, 3.3), s=0.75)
tcl = T('hook', 'claude')
visible(R1, tcl - 0.05)
pop(R1, tcl - 0.05, 0.75 * 0 + 1.0, dur=0.3, overshoot=1.3)
hop(R1, tcl + 0.3, END('hook'), 0.5, 0.12)
# guy: jolts back in his chair on the house pop, rocks while excited
key_rot(G, 0, (0, 0, 0)); key_rot(G, 0.12, (D(-8), 0, 0)); key_rot(G, 0.4, (D(-2), 0, 0))
for k in range(int(END('hook') / 0.35)):
    key_rot(G, 0.5 + k * 0.35, (D(-3 if k % 2 else 1), D(2 if k % 2 else -2), 0))
cam_key(cam, 0, (0.55, -6.6, 2.6), (0.6, 1.0, 2.15)); focus(0, 7.2)
cam_key(cam, END('hook') - 0.05, (0.75, -5.8, 2.55), (0.75, 1.0, 2.15))
jolt(0.14, 0.1); jolt(tcl, 0.05)

# ================================================================ WHAT: close on the house assembling on a desk, robot spins it
x = ZONE['what']
room(x)  # reuse the room look (window, shelves)
rbox('w_desk', (4.4, 2.0, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('w_deskfront', (4.4, 0.08, 1.5), BLUE2, (x, -0.1, 0.75), bevel=0.02)
lp = empty('w_laptop', (x - 0.95, 1.1, 1.56)); lp.rotation_euler = (0, 0, D(25))
rbox('w_lpb', (1.0, 0.7, 0.05), NAVY, (0, 0, 0.025), bevel=0.02, parent=lp)
hg = empty('w_lph', (0, 0.35, 0.05), parent=lp); hg.rotation_euler = (D(-105), 0, 0)
rbox('w_lpl', (1.0, 0.05, 0.7), NAVY, (0, 0, 0.35), bevel=0.02, parent=hg)
scrm = M('wscr', '#5C9BFF', emit=1.4)
rbox('w_lps', (0.9, 0.01, 0.6), scrm, (0, -0.03, 0.35), bevel=0.0, parent=hg)
tdesc = T('what', 'describe'); tsk = T('what', 'sketch'); tbuilds = T('what', 'builds', 1)
for t, e in ((x and 0, 1.4), (tdesc, 1.4), (tdesc + 0.15, 4.0), (tdesc + 0.5, 1.4), (tbuilds, 1.4), (tbuilds + 0.12, 4.0), (tbuilds + 0.45, 1.4)):
    key_emit(scrm, t, e)
# photo of a sketch floats up from the desk
sk = rbox('w_sketch', (0.8, 0.02, 0.64), M('sketchp', '#FFFFFF', emit=0.3), (x - 0.3, 0.3, 2.3), bevel=0.0)
for i, (a, b) in enumerate((((-0.15, 0.1), (0.1, 0.15)), ((0.1, 0.15), (0.1, -0.1)), ((-0.15, 0.1), (-0.15, -0.1)), ((-0.15, -0.1), (0.1, -0.1)))):
    limb(f'w_skl{i}', (a[0] * 1.6, -0.02, a[1] * 1.6), (b[0] * 1.6, -0.02, b[1] * 1.6), 0.012, NAVY, parent=sk)
visible(sk, tsk - 0.3, END('what')); pop(sk, tsk - 0.3, 1.0)
key_loc(sk, tsk - 0.3, (x - 0.3, 0.3, 2.3)); key_loc(sk, tbuilds, (x - 0.25, 0.3, 2.45)); key_loc(sk, tbuilds + 0.4, (x + 0.25, 0.8, 1.9))
key_scale(sk, tbuilds + 0.25, (1, 1, 1)); key_scale(sk, tbuilds + 0.45, (0, 0, 0))
H2 = build_house('h2', (x + 0.35, 0.95, 1.56), 1.05, [tbuilds + 0.05, tbuilds + 0.3, tbuilds + 0.55])
for i in range(3):
    lv = O[f'h2_lv{i}']
# before 'builds' the floors are hidden (only the glowing plate + blocks swirl), from 'called' a ghost wireframe-ish first floor
key_rot(H2, T('what'), (0, 0, D(-30))); key_rot(H2, END('what'), (0, 0, D(60)))
sparkles('spW', (x + 0.35, 0.95, 1.6), 1.3, 50, T('what'), END('what'))
R2 = robot('robo_w', (x + 1.05, 0.55, 1.62), s=0.5)
key_rot(R2, T('what'), (0, 0, D(20))); key_rot(R2, tbuilds, (0, 0, D(-20)))
hop(R2, T('what') + 0.2, END('what'), 0.55, 0.12)
# glowing blueprint ghost of the house from the start (so the shot isn't empty before it builds)
ghostm = bpy.data.materials.new('ghost'); ghostm.use_nodes = True
_gp = ghostm.node_tree.nodes['Principled BSDF']; _gp.inputs['Base Color'].default_value = hexrgb('#7FD3FF'); _gp.inputs['Alpha'].default_value = 0.28
_gp.inputs['Emission Color'].default_value = hexrgb('#7FD3FF'); _gp.inputs['Emission Strength'].default_value = 0.8
for i, (w, d, h, z) in enumerate([(1.2, 0.85, 0.42, 0.35), (1.05, 0.8, 0.4, 0.8), (0.8, 0.65, 0.36, 1.22)]):
    gb = rbox(f'w_ghost{i}', (w * 1.05, d * 1.05, h * 1.05), ghostm, (x + 0.35, 0.95, 1.56 + z * 1.05), bevel=0.02)
    visible(gb, T('what'), tbuilds + 0.1 + 0.25 * i)
    pop(gb, T('what') + 0.15 * i, 1.0, dur=0.3)
    key_emit(ghostm, tdesc, 0.8); key_emit(ghostm, tdesc + 0.2, 2.5); key_emit(ghostm, tdesc + 0.6, 0.8)
# chat bubble pops out of the laptop on "describe"
bub = empty('w_bubble', (x - 0.75, 0.6, 2.55))
rbox('w_bub', (0.7, 0.08, 0.36), WHITE, (0, 0, 0), bevel=0.1, parent=bub)
cone('w_bubtail', 0.08, 0.0, 0.16, WHITE, (-0.18, 0, -0.22), rot=(D(180), 0, D(20)), parent=bub, seg=8)
for k in range(3):
    sphere(f'w_dot{k}', 0.045, BLUE, (-0.16 + 0.16 * k, -0.05, 0), parent=bub, seg=12)
visible(bub, tdesc - 0.05, tsk - 0.35); pop(bub, tdesc - 0.05, 1.0, dur=0.3, overshoot=1.3)
cam_key(cam, T('what'), (x + 0.1, -4.9, 2.75), (x + 0.15, 1.0, 2.25)); focus(T('what'), 5.6)
cam_key(cam, END('what') - 0.05, (x + 0.35, -4.2, 2.65), (x + 0.3, 1.0, 2.25))
jolt(tbuilds + 0.05, 0.07)

# ================================================================ TEST: bird lands on the balcony, it glows red and wobbles
x = ZONE['test']
room(x)
rbox('t_desk', (4.4, 2.0, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('t_deskfront', (4.4, 0.08, 1.5), BLUE2, (x, -0.1, 0.75), bevel=0.02)
H3 = build_house('h3', (x, 0.95, 1.56), 1.25, [None, None, None])
tland = T('test', 'it'); tbend = T('test', 'bend'); tsnap = T('test', 'snap'); touch = T('test', 'ouch')
B3 = bird('bird_t', (x - 2.5, 0.2, 4.6), 0.45)
slab = O['h3_slab1']  # first-floor balcony slab
bz = O['h3_lv1'].location.z  # local
perch = (x - 0.05, 0.4, 1.56 + (0.8 + 0.4 / 2 + 0.06) * 1.25 + 0.02)
key_loc(B3, T('test'), (x - 2.6, 0.2, 4.6)); key_loc(B3, tland, perch)
key_rot(B3, T('test'), (0, D(-25), D(30))); key_rot(B3, tland, (0, 0, 0))
squash(B3, tland, 1.0)
# flapping wings on the way in
for sx in (-1, 1):
    w = O[f'bird_t_w{sx}']
    for k in range(int((tland - T('test')) / 0.1) + 1):
        key_rot(w, T('test') + k * 0.1, (0, D((-40 if k % 2 else 10) * sx), 0))
    key_rot(w, tland + 0.05, (0, D(-40 * sx), 0))
redm = M('stressRed', '#FF2A3A', 0.4, emit=2.2)
redov = rbox('h3_red', ((1.05 + 0.14) * 1.25, (0.8 + 0.14) * 1.25, 0.08 * 1.25), redm, (0, 0, 0.4 / 2 * 1.25 + 0.03 * 1.25), bevel=0.01, parent=O['h3_lv1'])
visible(redov, tbend - 0.05, END('test'))
for k in range(10):   # wobble the balcony floor + bird on 'bend', bigger on 'snap'
    a = 3 if k % 2 else -3
    key_rot(O['h3_lv1'], tbend + k * 0.09, (D(a * (0.5 if k < 5 else 1.4)), 0, 0))
key_rot(O['h3_lv1'], tbend + 1.0, (0, 0, 0))
key_loc(B3, tsnap - 0.02, perch); key_loc(B3, tsnap + 0.08, (perch[0], perch[1], perch[2] - 0.12)); key_loc(B3, tsnap + 0.25, (perch[0], perch[1], perch[2] - 0.04))
squash(B3, tsnap + 0.08, 1.0)
key_rot(B3, touch - 0.1, (0, 0, 0)); key_rot(B3, touch + 0.1, (0, 0, D(-15)))   # looks at the camera
sparkles('spT', (x, 0.95, 1.6), 1.4, 30, T('test'), END('test'))
cam_key(cam, T('test'), (x + 0.6, -4.6, 3.1), (x + 0.1, 0.95, 2.55)); focus(T('test'), 5.4)
cam_key(cam, tbend - 0.2, (x + 0.35, -3.7, 3.05), (x, 0.8, 2.65))
cam_key(cam, END('test') - 0.05, (x + 0.2, -3.2, 3.0), (x - 0.05, 0.6, 2.7))
jolt(tland, 0.05); jolt(tsnap, 0.12)

# ================================================================ BUILD: parts fly into rows, snap back; then the printer prints it
x = ZONE['build']
room(x)
rbox('b_desk', (5.0, 2.2, 0.1), WHITE, (x, 0.9, 1.5), bevel=0.03)
rbox('b_deskfront', (5.0, 0.08, 1.5), BLUE2, (x, -0.2, 0.75), bevel=0.02)
H4 = build_house('h4', (x, 1.0, 1.56), 1.0, [None, None, None])
tparts = T('build', 'parts'); tfit = T('build', 'fit'); tdl = T('build', 'download')
rows = [(-1.05, 0.7, 2.3), (0.0, 0.7, 3.2), (1.05, 0.7, 2.3)]
for i in range(3):
    lv = O[f'h4_lv{i}']; z0 = lv.location.z
    key_loc(lv, tparts - 0.1, (0, 0, z0))
    key_loc(lv, tparts + 0.35, (rows[i][0], rows[i][1] - 0.6, rows[i][2] - 1.56))
    key_rot(lv, tparts + 0.35, (0, 0, D(25 * (i - 1))))
    key_loc(lv, tfit - 0.05, (rows[i][0], rows[i][1] - 0.6, rows[i][2] - 1.56)); key_rot(lv, tfit - 0.05, (0, 0, D(25 * (i - 1))))
    key_loc(lv, tfit + 0.3 + 0.1 * i, (0, 0, z0)); key_rot(lv, tfit + 0.3 + 0.1 * i, (0, 0, 0))
    key_rot(lv, tparts - 0.1, (0, 0, 0))
for i in range(5):
    b = O[f'h4_fb{i}']
    key_scale(b, tparts - 0.1, (1, 1, 1)); key_scale(b, tparts + 0.3, (1.4, 1.4, 1.4)); key_scale(b, tfit + 0.4, (0.001, 0.001, 0.001))
sparkles('spB', (x, 1.0, 1.6), 1.6, 40, T('build'), tdl)
cam_key(cam, T('build'), (x, -5.8, 3.2), (x, 1.0, 2.55)); focus(T('build'), 6.6)
cam_key(cam, tdl - 0.12, (x + 0.2, -5.3, 3.15), (x, 1.0, 2.55))
jolt(tparts + 0.35, 0.07); jolt(tfit + 0.35, 0.09)
# printer zone
x = ZONE['print']
rbox('p_floor', (16, 14, 0.1), FLOOR, (x, 0, -0.05), bevel=0.0)
rbox('p_wall', (16, 0.2, 9), WALL, (x, 3.0, 4.5), bevel=0.0)
rbox('p_table', (6.4, 2.2, 0.12), WHITE, (x, 0.6, 1.0), bevel=0.04)
rbox('p_tablefront', (6.4, 0.1, 1.0), BLUE2, (x, -0.5, 0.5), bevel=0.02)
for i in range(4):
    rbox(f'p_book{i}', (0.14, 0.45, 0.6 - 0.06 * i), (BLUE, WHITE, BLUE2, ORANGE)[i], (x - 2.4 + 0.16 * i, 2.75, 3.2 + (0.6 - 0.06 * i) / 2), bevel=0.015)
rbox('p_shelf', (2.0, 0.5, 0.08), WHITE, (x - 2.0, 2.75, 3.16), bevel=0.02)
plant('p_plant', (x + 2.7, 1.3, 1.06), 0.9)
haze('hzP', x + 1.5, 2.2)
PR = printer('printer', (x, 0.7, 1.06), 0.85)
ph = O['printer_ph']; head = O['printer_head']; noz = O['printer_nozzle']
key_scale(ph, tdl, (1, 1, 0.02)); key_scale(ph, END('build'), (1, 1, 1))
hx0 = head.location.x
for k in range(int((END('build') - tdl) / 0.15) + 1):
    dx = (0.12 if k % 2 else -0.12) * 0.85
    key_loc(head, tdl + k * 0.15, (hx0 + dx, head.location.y, head.location.z)); key_loc(noz, tdl + k * 0.15, (hx0 + dx, noz.location.y, noz.location.z))
BB = bird('bird_p', (x - 1.3, 0.05, 1.06), 0.75)
MM = monster('mon', (x + 1.3, 0.05, 1.06), 0.75)
for o, ph_ in ((BB, 0.0), (MM, 0.2)):
    hop(o, tdl + ph_, DUR, 0.42, 0.18)
for sx in (-1, 1):
    w = O[f'bird_p_w{sx}']
    for k in range(int((DUR - tdl) / 0.12) + 1):
        key_rot(w, tdl + k * 0.12, (0, D((-60 if k % 2 else -20) * sx), 0))
cam_key(cam, tdl, (x, -5.3, 2.35), (x, 0.6, 1.8)); focus(tdl, 5.9)
cam_key(cam, END('build') - 0.05, (x, -4.7, 2.3), (x, 0.6, 1.8))
jolt(tdl, 0.06)

# ================================================================ CATCH: the robot plops onto the house roof: it holds; happy hop
x = ZONE['build']
tbeta = T('catch', 'beta'); tholds = T('catch', 'holds'); treal = T('catch', 'real')
R5 = robot('robo_c', (x + 2.2, 0.6, 1.56), s=0.55)
visible(R5, T('catch'))
roof = (x, 1.0, 1.56 + (1.22 + 0.36 / 2 + 0.06) * 1.0 + 0.02)
key_loc(R5, T('catch'), (x + 1.9, 0.5, 1.56)); key_loc(R5, tholds - 0.4, (x + 1.9, 0.5, 1.56))
key_loc(R5, tholds - 0.1, (x + 0.9, 0.7, roof[2] + 1.0)); key_loc(R5, tholds + 0.15, roof)
squash(R5, tholds + 0.15, 1.0)
for i in range(3):
    lv = O[f'h4_lv{i}']
    key_scale(lv, tholds + 0.15, (1, 1, 1)); key_scale(lv, tholds + 0.25, (1.06, 1.06, 0.9)); key_scale(lv, tholds + 0.4, (1, 1, 1))
hop(R5, T('catch'), tholds - 0.4, 0.5, 0.1)
key_loc(R5, treal, roof); key_loc(R5, treal + 0.2, (roof[0], roof[1], roof[2] + 0.35)); key_loc(R5, treal + 0.42, roof)
key_rot(R5, T('catch'), (0, 0, D(-30))); key_rot(R5, tholds + 0.15, (0, 0, 0))
sparkles('spC', (x, 1.0, 1.6), 1.6, 40, T('catch'), END('catch'))
cam_key(cam, T('catch'), (x - 0.9, -4.8, 3.2), (x - 0.1, 1.0, 2.6)); focus(T('catch'), 5.7)
cam_key(cam, END('catch') - 0.05, (x - 0.5, -4.2, 3.25), (x, 1.0, 2.7))
jolt(tholds + 0.15, 0.1)

# ================================================================ ENDING: back in the room, everyone celebrates
tn = T('ending')
BE = bird('bird_e', (1.75, -0.7, 0.0), 0.75)
ME = monster('mon_e', (2.75, -0.3, 0.0), 0.72)
for o in (BE, ME):
    visible(o, tn); hop(o, tn, DUR, 0.4, 0.12)
R6 = O['robo']
key_loc(R6, tn - 0.01, (0.6, 0.7, 3.3)); hop(R6, tn, DUR, 0.45, 0.15)
for k in range(int((DUR - tn) / 0.3) + 1):
    key_rot(R6, tn + k * 0.3, (0, D(12 if k % 2 else -12), 0))
cam_key(cam, tn, (0.45, -7.4, 2.7), (0.5, 1.0, 2.15)); focus(tn, 8.2)
cam_key(cam, DUR, (0.4, -8.0, 2.75), (0.45, 1.0, 2.15))
jolt(T('ending', 'build'), 0.06)

# camera keys linear (no Bezier overshoot after cuts)
ad = cam.animation_data
if ad and ad.action:
    try:
        fcs = ad.action.fcurves
    except Exception:
        fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

args = sys.argv
if '--stills' in args:
    ts = [float(v) for v in args[args.index('--stills') + 1].split(',')]
    os.makedirs(os.path.join(HERE, 'out3d/stills'), exist_ok=True)
    for t in ts:
        bpy.context.scene.frame_set(F(t))
        bpy.context.scene.render.filepath = os.path.join(HERE, f'out3d/stills/t{t:05.2f}.png')
        bpy.ops.render.render(write_still=True)
if '--render' in args:
    st_ = int(args[args.index('--step') + 1]) if '--step' in args else 1
    fs = int(args[args.index('--from') + 1]) if '--from' in args else None
    fe = int(args[args.index('--to') + 1]) if '--to' in args else None
    render_frames(os.path.join(HERE, 'out3d/frames'), fs, fe, st_)
