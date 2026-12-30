"""Animation helpers for lifelike motion (owner, 30 Dec 2026: "the movements don't look good, no life, no flow,
everyone will say this is an AI video"). Principles: render every frame (24 fps), eased Bezier keys (never linear
except holds at cuts), anticipation -> action -> overshoot -> settle, overlapping/offset timing, idle life on every
character (breathing, blinking, hover, sway), arcs instead of straight lines, a gentle handheld camera."""
import math, random
import bpy

FPS = 24


def F(t):
    return int(round(t * FPS)) + 1


def _key(obj, path, t, val, interp=None):
    setattr(obj, path, val)
    obj.keyframe_insert(path, frame=F(t))
    if interp:
        set_interp(obj, path, F(t), interp)


def fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except Exception:
        return [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]


def set_interp(obj, path, frame, interp):
    for fc in fcurves(obj):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == frame:
                    kp.interpolation = interp


def ease_all(obj, easing='AUTO'):
    """Bezier with ease in/out on every key (Blender default), handles auto-clamped (no overshoot past a key)."""
    for fc in fcurves(obj):
        for kp in fc.keyframe_points:
            if kp.interpolation != 'CONSTANT':
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'


def loc(obj, t, v):
    _key(obj, 'location', t, v)


def rot(obj, t, v):
    _key(obj, 'rotation_euler', t, v)


def scl(obj, t, v):
    if isinstance(v, (int, float)):
        v = (v, v, v)
    _key(obj, 'scale', t, v)


# ---------------------------------------------------------------- camera
class Cam:
    """Shots with eased moves; a cut holds the old pose to the frame before the cut (CONSTANT), then jumps."""
    def __init__(self, cam):
        self.cam = cam
        self.last = None

    def pose(self, t, loc_, target, cut=False):
        from mathutils import Vector
        c = self.cam
        if cut and self.last is not None:
            # hold the previous pose until one frame before the cut
            fr = F(t) - 1
            c.location = self.last[0]; c.rotation_euler = self.last[1]
            c.keyframe_insert('location', frame=fr); c.keyframe_insert('rotation_euler', frame=fr)
            set_interp(c, 'location', fr, 'CONSTANT'); set_interp(c, 'rotation_euler', fr, 'CONSTANT')
        c.location = loc_
        d = Vector(target) - Vector(loc_)
        c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        c.keyframe_insert('location', frame=F(t)); c.keyframe_insert('rotation_euler', frame=F(t))
        self.last = (tuple(c.location), tuple(c.rotation_euler))

    def handheld(self, strength=0.006, scale=38.0, loc_strength=0.012):
        for fc in fcurves(self.cam):
            if fc.data_path in ('rotation_euler', 'location'):
                m = fc.modifiers.new('NOISE')
                m.strength = strength if fc.data_path == 'rotation_euler' else loc_strength
                m.scale = scale; m.phase = random.uniform(0, 100)


# ---------------------------------------------------------------- character life
def breathe(obj, t0, t1, period=1.7, amt=0.025, base=(1, 1, 1)):
    t = t0; k = 0
    while t <= t1 + period:
        s = 1 + (amt if k % 2 else 0)
        scl(obj, t, (base[0] * (1 + (s - 1) * 0.4), base[1] * (1 + (s - 1) * 0.4), base[2] * s)); t += period / 2; k += 1


def blink(eyes, t0, t1, every=2.6, base=(1, 1, 1)):
    t = t0 + random.uniform(0.3, 1.0)
    scl(eyes, t0, base)
    while t < t1:
        scl(eyes, t - 0.05, base); scl(eyes, t, (base[0], base[1], base[2] * 0.08)); scl(eyes, t + 0.07, base)
        t += every * random.uniform(0.7, 1.3)


def hover(obj, t0, t1, amp=0.07, period=1.3, tilt=5.0):
    z0 = obj.location.z; x0 = obj.location.x; y0 = obj.location.y; r0 = tuple(obj.rotation_euler)
    t = t0; k = 0
    while t <= t1 + period:
        up = (k % 2 == 0)
        loc(obj, t, (x0, y0, z0 + (amp if up else -amp)))
        rot(obj, t, (r0[0], r0[1] + math.radians(tilt if up else -tilt) * 0.6, r0[2] + math.radians(tilt * 0.5 if k % 4 < 2 else -tilt * 0.5)))
        t += period / 2; k += 1


def hop(obj, t0, t1, every=0.5, h=0.18, squash=True):
    """Bouncy hop with stretch on take-off and squash on landing."""
    x0, y0, z0 = tuple(obj.location); s0 = tuple(obj.scale)
    t = t0
    while t < t1:
        loc(obj, t, (x0, y0, z0)); scl(obj, t, (s0[0] * 1.12, s0[1] * 1.12, s0[2] * 0.85) if squash else s0)
        loc(obj, t + every * 0.12, (x0, y0, z0 + h * 0.15)); scl(obj, t + every * 0.12, (s0[0] * 0.92, s0[1] * 0.92, s0[2] * 1.12))
        loc(obj, t + every * 0.5, (x0, y0, z0 + h)); scl(obj, t + every * 0.5, s0)
        t += every
    loc(obj, t, (x0, y0, z0)); scl(obj, t, s0)


def pop_in(obj, t, s=1.0, dur=0.35):
    """Scale from 0 with anticipation-free overshoot and settle (eased)."""
    scl(obj, t, 0.001); scl(obj, t + dur * 0.55, s * 1.18); scl(obj, t + dur * 0.8, s * 0.95); scl(obj, t + dur, s)


def fly_arc(obj, t0, t1, p0, p1, lift=1.0, spin=(0, 0, 0), land_squash=True):
    """Fly from p0 to p1 along an arc (apex lifted), rotating, with a squash on landing."""
    mid = tuple((a + b) / 2 for a, b in zip(p0, p1)); mid = (mid[0], mid[1], max(p0[2], p1[2]) + lift)
    loc(obj, t0, p0); loc(obj, (t0 + t1) / 2, mid); loc(obj, t1, p1)
    r0 = tuple(obj.rotation_euler)
    rot(obj, t0, tuple(r + s for r, s in zip(r0, spin))); rot(obj, t1, r0)
    if land_squash:
        s0 = tuple(obj.scale)
        scl(obj, t1, (s0[0] * 1.15, s0[1] * 1.15, s0[2] * 0.8)); scl(obj, t1 + 0.1, (s0[0] * 0.95, s0[1] * 0.95, s0[2] * 1.06)); scl(obj, t1 + 0.22, s0)


def spin_forever(obj, t0, t1, axis=2, turns=1.0):
    r0 = list(obj.rotation_euler)
    r1 = list(r0); r1[axis] += turns * 2 * math.pi
    rot(obj, t0, tuple(r0)); rot(obj, t1, tuple(r1))
    for fc in fcurves(obj):
        if fc.data_path == 'rotation_euler':
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'   # constant spin is the one place linear is right


def orbit(obj, center, R, z, t0, t1, turns=1.0, phase=0.0, step=0.2, bob=0.05):
    n = int((t1 - t0) / step) + 1
    for i in range(n + 1):
        t = t0 + i * step
        a = phase + turns * 2 * math.pi * (t - t0) / (t1 - t0)
        loc(obj, t, (center[0] + R * math.cos(a), center[1] + R * math.sin(a), z + bob * math.sin(a * 3)))
