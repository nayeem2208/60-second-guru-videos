"""Blender build: These stitches vanish (25 Dec 2026). No host on screen."""
import sys, json, math, os
sys.path.insert(0, '/home/claude/60-second-guru-videos/templates/blender-3d')
import bpy
from lib3d import *  # noqa
from lib3d import _finish

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
SC = {s['id']: s for s in TL['scenes']}
DUR = TL['duration']
R90 = math.radians(90)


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
studio(length=800, flash_keys=[(T('chains', mark='f'), END('chains')), (T('ending'), END('ending'))])
cam = camera(lens=35)
for L in lights():
    L.parent = cam
    L.location = (L.location.x, L.location.z - 5, L.location.y + 12)


def jolt(obj, t, amp=0.15):
    bpy.context.scene.frame_set(F(t))
    base = obj.matrix_world.translation.copy()
    for dt, dx in ((0, 0), (0.04, amp), (0.08, -amp * 0.8), (0.12, amp * 0.5), (0.17, 0)):
        obj.location = (base.x + dx, base.y, base.z + dx * 0.4)
        obj.keyframe_insert('location', frame=F(t + dt))


ORDER = ['hook', 'job', 'chains', 'gone', 'catgut', 'ending']
ZONE = {k: i * 40 for i, k in enumerate(ORDER)}

red = mat('red3d', BRAND['red'], rough=0.35, coat=0.5)
white3d = mat('white3d', '#FFFFFF', rough=0.35, coat=0.4)
sky3d = mat('sky3d', BRAND['sky'], rough=0.3, coat=0.6)
skyL = mat('skyL3d', '#9FD0F5', rough=0.2, coat=0.6)
navy3d = mat('navy3d', BRAND['navy'], rough=0.4, coat=0.5)
yellow3d = mat('yellow3d', BRAND['yellow'], rough=0.35, coat=0.5)
skin = mat('skin3d', '#F2B99A', rough=0.55, coat=0.3)
skinD = mat('skinD3d', '#D98F73', rough=0.55, coat=0.3)
wound = mat('wound3d', '#C62828', rough=0.4, coat=0.4)
heal = mat('heal3d', '#FFC9C9', rough=0.4, emit=0.6, coat=0.4)
steel = mat('steel3d', '#C9D3DD', rough=0.18, metal=0.9, coat=0.3)
vessel = mat('vessel3d', '#EF6A6A', rough=0.35, coat=0.5)
kidney_m = mat('kidney3d', '#B5473E', rough=0.4, coat=0.5)
liver_m = mat('liver3d', '#8E3B32', rough=0.4, coat=0.5)
gut_m = mat('gut3d', '#E8C08A', rough=0.45, coat=0.4)
wool = mat('wool3d', '#FBFBF7', rough=0.8, coat=0.1)


def C(scene, t, d=8.2, tz=2.3, cz=4.0, dx=0.0):
    z = ZONE[scene]
    cam_key(cam, t, (z + 0.2 + dx, -d, cz), (z + 0.2 + dx * 0.5, 0, tz))


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=14)
    o = bpy.context.active_object
    o.name = name
    o.location = loc; o.rotation_euler = rot
    if parent:
        o.parent = parent
    return _finish(o, m)


def stitch(name, x, z, w, parent=None, m=None):
    """A horizontal blue stitch (capsule) centred at x, z, w long, in front of the skin."""
    return capsule(name, 0.1, w, m or sky3d, (x + w, -0.42, z), rot=(0, R90, 0), parent=parent)


def scissors(name, loc, s=1.0):
    e = empty(name, loc); e.scale = (s, s, s)
    for i, a in enumerate((18, -18)):
        arm = empty(f'{name}_a{i}', (0, 0, 0), parent=e)
        arm.rotation_euler = (0, math.radians(a), 0)
        capsule(f'{name}_bl{i}', 0.09, 1.5, steel, (0, 0, 1.6), rot=(0, 0, 0), parent=arm)
        torus(f'{name}_h{i}', 0.32, 0.08, red, (0, 0, -0.35), rot=(R90, 0, 0), parent=arm)
    sphere(f'{name}_pin', 0.11, navy3d, (0, -0.1, 0.1), parent=e)
    return e


def drop(name, loc, s=1.0, m=None, parent=None):
    e = empty(name, loc, parent=parent); e.scale = (s, s, s)
    sphere(f'{name}_b', 0.22, m or skyL, (0, 0, 0), parent=e)
    cyl(f'{name}_t', 0.0001, 0.01, m or skyL, (0, 0, 0), parent=e, bevel=0)  # placeholder
    bpy.data.objects[f'{name}_t'].hide_render = True
    # teardrop tip
    me = bpy.data.meshes.new(f'{name}_tip')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.21, radius2=0.0, depth=0.36)
    bm.to_mesh(me); bm.free()
    tip = bpy.data.objects.new(f'{name}_tip', me)
    bpy.context.scene.collection.objects.link(tip)
    tip.location = (0, 0, 0.17); tip.parent = e
    _finish(tip, m or skyL)
    return e


# ---------------------------------------------- 1. hook: a big stitched cut, scissors NO, stitches vanish, ?
z = ZONE['hook']
arm = empty('skinA', (z + 0.2, 0, 2.0))
rbox('skinA_s', (4.2, 0.7, 3.4), skin, (0, 0, 0), bevel=0.5, parent=arm)
rbox('skinA_c', (0.16, 0.1, 2.6), wound, (0, -0.33, 0), bevel=0.05, parent=arm)
sts = []
for i, zz in enumerate((0.95, 0.32, -0.32, -0.95)):
    s = stitch(f'stA{i}', -0.55, zz, 1.1, parent=arm)
    sts.append(s)
key_rot(arm, 0, (0, math.radians(-8), math.radians(-14))); key_rot(arm, END('hook'), (0, math.radians(4), math.radians(10)))
key_scale(arm, 0, 0.92); key_scale(arm, 0.22, 1.06); key_scale(arm, 0.4, 1.0)
xa = text3d('noX', 'X', red, (z + 1.55, -1.0, 1.0), size=1.3, extrude=0.3, bevel=0.05)
visible(xa, 0.22, T('hook', mark='b')); pop(xa, 0.22, 1.0, dur=0.25)
tv = T('hook', word='vanish')
for i, s in enumerate(sts):
    ti = tv + i * 0.18
    key_scale(s, ti, 1.0); key_scale(s, ti + 0.25, (0.01, 0.01, 0.01))
q = text3d('qA', '?', red, (z + 1.4, -1.8, 2.2), size=2.6, extrude=0.4, bevel=0.06)
tw = T('hook', word='where')
visible(q, tw); pop(q, tw, 1.0, dur=0.3)
key_rot(q, tw, (R90, 0, math.radians(-15))); key_rot(q, END('hook'), (R90, 0, math.radians(12)))
C('hook', 0, d=7.0, tz=2.6, cz=4.2); C('hook', END('hook') - 0.05, d=6.2, tz=2.6, cz=4.2)
jolt(cam, 0.25, amp=0.22); jolt(cam, tw, amp=0.15)

# ---------------------------------------------- 2. job: two edges pulled together, new tissue grows
z = ZONE['job']
L_ = empty('edgeL', (z - 1.4, 0, 2.0)); rbox('edgeL_s', (2.0, 0.7, 3.0), skin, (0, 0, 0), bevel=0.4, parent=L_)
R_ = empty('edgeR', (z + 1.8, 0, 2.0)); rbox('edgeR_s', (2.0, 0.7, 3.0), skin, (0, 0, 0), bevel=0.4, parent=R_)
gapm = rbox('gapJ', (1.2, 0.3, 2.6), wound, (z + 0.2, 0.25, 2.0), bevel=0.1)
tc = T('job', word='together')
key_loc(L_, T('job'), (z - 1.4, 0, 2.0)); key_loc(L_, tc, (z - 0.85, 0, 2.0))
key_loc(R_, T('job'), (z + 1.8, 0, 2.0)); key_loc(R_, tc, (z + 1.25, 0, 2.0))
key_scale(gapm, T('job'), 1.0); key_scale(gapm, tc, (0.12, 1, 1))
sj = []
for i, zz in enumerate((0.9, 0.0, -0.9)):
    e = empty(f'stJ{i}', (z + 0.2, -0.45, 2.0 + zz))
    capsule(f'stJ{i}_c', 0.1, 1.2, sky3d, (0.6, 0, 0), rot=(0, R90, 0), parent=e)
    ti = T('job', word='stitch') + i * 0.25
    visible(e, ti); pop(e, ti, 1.0, dur=0.25)
    key_scale(e, tc - 0.3, 1.0); key_scale(e, tc, (0.7, 1, 1))
    sj.append(e)
th = T('job', word='heals')
tis = rbox('tissueJ', (0.3, 0.2, 2.6), heal, (z + 0.2, -0.3, 2.0), bevel=0.08)
visible(tis, th)
key_scale(tis, th, (1, 1, 0.01)); key_scale(tis, th + 0.6, (1, 1, 1.0))
for i in range(5):
    sp = sphere(f'spJ{i}', 0.09, yellow3d, (z + 0.2 + (i - 2) * 0.35, -0.9, 3.4 - i * 0.15))
    visible(sp, th + 0.1 * i, END('job')); pop(sp, th + 0.1 * i, 1.0, dur=0.25)
C('job', T('job'), d=7.0, tz=2.6, cz=4.2); C('job', END('job') - 0.05, d=6.3, tz=2.6, cz=4.2, dx=0.2)
jolt(cam, tc, amp=0.16)

# ---------------------------------------------- 3. chains: bead chain, water drops, links snap (sky flash at f)
z = ZONE['chains']
N = 7
beads, links = [], []
for i in range(N):
    x = z + 0.2 + (i - 3) * 0.52
    zz = 1.7 + 0.4 * math.sin(i * 1.1)
    b = sphere(f'bead{i}', 0.25, sky3d if i % 2 == 0 else white3d, (x, -0.6, zz))
    tb = T('chains', word='long') + i * 0.12
    pop(b, tb, 1.0, dur=0.25)
    if T('chains') < tb:
        visible(b, T('chains'))
    beads.append((b, x, zz))
for i in range(N - 1):
    (b0, x0, z0), (b1, x1, z1) = beads[i], beads[i + 1]
    ang = math.atan2(z1 - z0, x1 - x0)
    lk = cyl(f'link{i}', 0.07, 0.52, navy3d, ((x0 + x1) / 2, -0.6, (z0 + z1) / 2), rot=(0, R90 - ang, 0), bevel=0.01)
    tl = T('chains', word='long') + i * 0.12 + 0.1
    pop(lk, tl, 1.0, dur=0.2)
    links.append(lk)
tf = T('chains', mark='f')
twa = T('chains', word='water')
for i, x in enumerate((-1.3, 0.1, 1.4)):
    d = drop(f'dropC{i}', (z + 0.2 + x, -1.0, 6.5), 0.9)
    t0 = twa + i * 0.2
    visible(d, t0)
    key_loc(d, t0, (z + 0.2 + x, -1.0, 6.5)); key_loc(d, t0 + 0.45, (z + 0.2 + x, -1.0, 2.9))
    key_scale(d, t0 + 0.45, 0.9); key_scale(d, t0 + 0.6, (1.3, 1.3, 0.4)); key_scale(d, t0 + 0.75, 0.01)
tsn = T('chains', word='snaps')
for i, lk in enumerate(links):
    ti = tsn + i * 0.3
    key_scale(lk, ti, 1.0); key_scale(lk, ti + 0.12, (1.4, 1.4, 0.01))
for i, (b, x, zz) in enumerate(beads):
    ti = tsn + max(0, i - 1) * 0.3 + 0.1
    key_loc(b, ti, (x, -0.6, zz)); key_loc(b, ti + 0.4, (x + (i - 3) * 0.12, -0.6, zz + (0.35 if i % 2 else -0.3)))
C('chains', T('chains'), d=7.0, tz=2.4); C('chains', tf, d=6.6, tz=2.4); C('chains', END('chains') - 0.05, d=6.0, tz=2.4)
jolt(cam, tf, amp=0.2); jolt(cam, tsn, amp=0.18)

# ---------------------------------------------- 4. gone: pieces drift through a blood vessel to kidney + liver
z = ZONE['gone']
ves = cyl('vessel', 0.85, 7.0, vessel, (z + 0.2, 0.6, 2.2), rot=(0, R90, 0), bevel=0.05)
pcs = []
for i in range(6):
    p = sphere(f'pc{i}', 0.18, sky3d if i % 2 else white3d, (z - 2.6 + i * 0.45, -0.6, 2.2 + 0.3 * math.sin(i * 1.7)))
    pcs.append(p)
    key_loc(p, T('gone'), (z - 2.4 + i * 0.4, -0.6, 2.2 + 0.3 * math.sin(i * 1.7)))
    key_loc(p, T('gone', mark='i'), (z - 0.6 + i * 0.4, -0.6, 2.2 + 0.3 * math.cos(i * 1.7)))
tk = T('gone', word='kidneys'); tlv = T('gone', word='liver')
kid = empty('kidney', (z - 1.0, -0.9, 0.75))
sphere('kid_a', 0.55, kidney_m, (0, 0, 0.25), scale=(0.8, 0.6, 1.0), parent=kid)
sphere('kid_b', 0.5, kidney_m, (0.12, 0, -0.35), scale=(0.8, 0.6, 0.9), parent=kid)
visible(kid, tk); pop(kid, tk, 1.0, dur=0.3)
liv = empty('liver', (z + 1.4, -0.9, 0.75))
sphere('liv_a', 0.7, liver_m, (0, 0, 0), scale=(1.4, 0.6, 0.7), parent=liv)
sphere('liv_b', 0.45, liver_m, (-0.5, 0, 0.2), scale=(1.0, 0.6, 0.8), parent=liv)
visible(liv, tlv); pop(liv, tlv, 1.0, dur=0.3)
tcl = T('gone', word='clear')
for i, p in enumerate(pcs):
    tgt = (z - 1.0, -0.9, 0.9) if i % 2 == 0 else (z + 1.4, -0.9, 0.9)
    key_loc(p, tcl + i * 0.08, tuple(p.location))
    key_loc(p, tcl + i * 0.08 + 0.45, tgt)
    key_scale(p, tcl + i * 0.08 + 0.35, 1.0); key_scale(p, tcl + i * 0.08 + 0.5, 0.01)
for o, t0 in ((kid, tcl + 0.5), (liv, tcl + 0.6)):
    key_scale(o, t0, 1.0); key_scale(o, t0 + 0.1, 1.12); key_scale(o, t0 + 0.25, 1.0)
chk = text3d('chk', 'GONE', white3d, (z + 0.2, -1.3, 3.4), size=0.9, extrude=0.25, bevel=0.04)
tj = T('gone', mark='j')
visible(chk, tj); pop(chk, tj, 1.0, dur=0.3)
C('gone', T('gone'), d=7.8, tz=2.5); C('gone', END('gone') - 0.05, d=7.0, tz=2.4)
jolt(cam, tj, amp=0.18)

# ---------------------------------------------- 5. catgut: CATGUT text, a sheep, an immune cell eats the thread
z = ZONE['catgut']
cg = text3d('catgutT', 'CATGUT', red, (z + 0.2, -0.8, 3.3), size=0.75, extrude=0.3, bevel=0.05)
tcg = T('catgut', word='catgut')
visible(cg, tcg); pop(cg, tcg, 1.0, dur=0.35)
thread = empty('gutT', (z + 0.2, -0.8, 2.0))
for i in range(5):
    torus(f'gutT{i}', 0.32, 0.07, gut_m, (-0.9 + i * 0.45, 0, 0), rot=(0, R90 * 0.15, 0), parent=thread)
pop(thread, T('catgut'), 1.6, dur=0.3)
key_rot(thread, T('catgut'), (0, 0, 0)); key_rot(thread, T('catgut', mark='m'), (0, math.radians(40), 0))
tsh = T('catgut', word='sheep')
sh = empty('sheep', (z - 1.2, -0.6, 0.0))
for i, (x, zz) in enumerate(((-0.35, 0.95), (0.35, 0.95), (0, 1.25), (0, 0.8), (-0.55, 1.15), (0.55, 1.15))):
    sphere(f'sh_w{i}', 0.45, wool, (x, 0, zz), parent=sh)
sphere('sh_head', 0.32, navy3d, (0.85, -0.05, 1.3), scale=(1.1, 0.9, 0.9), parent=sh)
sphere('sh_eye', 0.07, white3d, (1.05, -0.25, 1.4), parent=sh)
for i, x in enumerate((-0.4, -0.1, 0.25, 0.5)):
    capsule(f'sh_l{i}', 0.08, 0.4, navy3d, (x, 0.1 if i % 2 else -0.1, 0.55), parent=sh)
visible(sh, tsh, T('catgut', mark='m')); pop(sh, tsh, 1.0, dur=0.3)
tm = T('catgut', mark='m')
cell = empty('cell', (z + 2.6, -0.8, 2.0))
sphere('cell_b', 0.7, skyL, (0, 0, 0), parent=cell)
sphere('cell_n', 0.3, sky3d, (0.15, 0.1, 0.1), parent=cell)
for i, x in enumerate((-0.25, 0.1)):
    sphere(f'cell_e{i}', 0.12, white3d, (x - 0.1, -0.6, 0.25), parent=cell)
    sphere(f'cell_p{i}', 0.06, navy3d, (x - 0.15, -0.7, 0.25), parent=cell)
visible(cell, tm)
key_loc(cell, tm, (z + 3.2, -0.8, 2.0)); key_loc(cell, tm + 0.35, (z + 1.3, -0.8, 2.0)); key_loc(cell, END('catgut') - 0.1, (z - 0.6, -0.8, 2.0))
for k in range(8):
    key_scale(cell, tm + 0.35 + k * 0.2, (1.15, 1.15, 0.9) if k % 2 else (0.95, 0.95, 1.1))
key_scale(thread, tm + 0.4, 1.6); key_scale(thread, END('catgut') - 0.2, (0.01, 0.01, 0.01))
C('catgut', T('catgut'), d=7.6, tz=2.5); C('catgut', END('catgut') - 0.05, d=6.8, tz=2.5)
jolt(cam, tcg, amp=0.2)

# ---------------------------------------------- 6. ending: YES / NO buttons, + FOLLOW (sky backdrop)
z = ZONE['ending']
for i, (txt, x, m) in enumerate((('YES', -1.0, white3d), ('NO', 1.4, white3d))):
    e = empty(f'btn{i}', (z + x, -0.6, 2.2))
    rbox(f'btn{i}_p', (2.0, 0.6, 1.1), m, (0, 0, 0), bevel=0.5, parent=e)
    text3d(f'btn{i}_x', txt, red if i else sky3d, (0, -0.35, -0.04), size=0.62, extrude=0.08, bevel=0.015, parent=e)
    tb = T('ending', word='yes' if i == 0 else 'no')
    visible(e, T('ending') + 0.05); pop(e, T('ending') + 0.05 + i * 0.15, 1.0, dur=0.3)
    key_scale(e, tb, 1.0); key_scale(e, tb + 0.1, (1.12, 1.12, 0.9)); key_scale(e, tb + 0.25, 1.0)
st_end = empty('stE', (z + 0.2, -0.9, 3.4))
rbox('stE_s', (3.2, 0.3, 0.7), skin, (0, 0, 0), bevel=0.3, parent=st_end)
for i, x in enumerate((-0.9, 0.0, 0.9)):
    capsule(f'stE{i}', 0.07, 0.5, sky3d, (x, -0.2, 0.25), parent=st_end)
visible(st_end, T('ending')); pop(st_end, T('ending'), 1.0, dur=0.3)
fol = empty('follow', (z + 0.2, -1.4, 0.9))
rbox('follow_p', (3.0, 0.4, 0.75), navy3d, (0, 0, 0), bevel=0.42, parent=fol)
text3d('follow_x', '+ FOLLOW', white3d, (0, -0.25, -0.02), size=0.46, extrude=0.04, bevel=0.01, parent=fol)
visible(fol, T('ending', mark='o')); pop(fol, T('ending', mark='o'), 1.0, dur=0.3)
C('ending', T('ending'), d=8.6); C('ending', END('ending'), d=7.8)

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
