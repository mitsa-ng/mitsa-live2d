"""Rig the wave: ParamWave raises the arm (0..1), ParamWaveSwing swings the forearm (-1..1), plus a Wave motion.

The bend is an angular shear around the sleeve crease: a vertex turns by angle * weight, and the weight only
depends on its direction from the crease, so the sleeve outline slides along arcs and cannot tear.
"""
import math
from collections import defaultdict

CREASE = (1060.0, 835.0)    # inner elbow fold of arm_l_wave, canvas px
WRIST = (1262.0, 712.0)     # centre of the cuff opening
ARMLET = (1000.0, 768.0)    # where arm_l_down leaves the armlet
SWING_IN, SWING_OUT = -9.0, 15.0    # forearm degrees at swing -1 / +1 (clockwise positive)
HAND_LAG = 0.55             # extra hand turn at the wrist, as a share of the forearm angle
UNFOLD = 58.0               # forearm opening when the raised arm first appears
LIFT = -18.0                # how far the hanging arm lifts before the swap
BANDS = 9


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def forearm_weight(x, y):
    a = math.degrees(math.atan2(y - CREASE[1], x - CREASE[0]))
    if a < -95:
        a += 360
    return smooth((155 - a) / 130)


def hand_weight(x, y):
    ux, uy = WRIST[0] - 1180, WRIST[1] - 930     # forearm direction
    n = math.hypot(ux, uy)
    return smooth((((x - WRIST[0]) * ux + (y - WRIST[1]) * uy) / n + 25) / 60)


def lift_weight(x, y):
    return smooth(math.hypot(x - ARMLET[0], y - ARMLET[1]) / 170 - 0.15) if y > 752 else 0.0


def turns(points, weight, degrees, pivot):
    """Rotate operations that give every vertex degrees * weight, in at most BANDS + 1 groups."""
    groups = defaultdict(list)
    for i, (x, y) in points.items():
        b = round(weight(x, y) * BANDS)
        if b:
            groups[b].append(i)
    return [{"type": "rotate", "degrees": degrees * b / BANDS, "pivot": pivot, "selection": {"indices": ix}}
            for b, ix in sorted(groups.items())]


def wave_clip():
    """Raise, three full back-and-forth swings, lower."""
    key = lambda t, v: {"time": t, "value": v, "interpolation": "BEZIER"}
    curve = lambda p, *ks: {"parameter": p, "keys": [key(t, v) for t, v in ks]}
    swing = [(0.0, 0.0), (0.45, 0.0)] + [(0.45 + 0.27 * (i + 1), 1.0 if i % 2 == 0 else -1.0) for i in range(7)]
    end = swing[-1][0] + 0.25
    total = round(end + 0.6, 2)
    swing += [(end, 0.0), (total, 0.0)]
    hold = lambda p, v, rest: curve(p, (0.0, rest), (0.45, v), (end, v), (total, rest))
    return {"id": "wave", "name": "Wave", "loop": False, "duration": total, "fps": 30, "fade_in": 0.2, "fade_out": 0.4,
            "enabled": True, "curves": [
                curve("ParamWave", (0.0, 0.0), (0.42, 1.0), (end, 1.0), (total, 0.0)),
                curve("ParamWaveSwing", *swing),
                hold("ParamAngleZ", 7.0, 0.0), hold("ParamMouthForm", 0.5, 0.0)]}


def apply(p2l, canvas_bounds):
    """canvas_bounds: layer id -> (left, top, width, height) on the canvas."""
    for pid, name, lo in (("ParamWave", "揮手 舉起", 0.0), ("ParamWaveSwing", "揮手 左右擺", -1.0)):
        p2l.edit("parameter_create", parameter_id=pid, name=name, min=lo, max=1.0, default=0.0, kind="normal", repeat=False)
    # alphaCoverage: the default mesh clips soft edges, which cuts the faded hair strokes off square
    for layer in ("arm_l_down", "arm_l_wave", "hair_gather", "hair_temple", "hair_front"):
        p2l.edit("layer_mesh_update", layer_id=layer,
                 changes={"interiorDensity": 20.0, "outerMargin": 4.0, "alphaCoverage": True})
        p2l.edit("layer_mesh_rebuild", layer_id=layer)
    items, _ = p2l.call("workspace_inspect", {"scope": "objects", "limit": 64})
    mesh = {i.get("layerId"): i["target"] for i in items["items"] if i["target"].startswith("mesh:")}

    def points(layer):
        topo, _ = p2l.call("mesh_get_topology", {"target": mesh[layer], "limit": 4096})
        x0, y0, x1, y1 = topo["bounds"]
        L, T, W, H = canvas_bounds[layer]
        return {i: (L + (x - x0) / (x1 - x0) * W, T + (y - y0) / (y1 - y0) * H) for i, x, y in topo["items"]}

    def unit(layer, p):
        L, T, W, H = canvas_bounds[layer]
        return [(p[0] - L) / W, (p[1] - T) / H]

    forms = []     # (target, key, operations, opacity)
    pts = points("arm_l_down")
    # The swap sits off round values so a linear fade does not land on the one value that shows both arms.
    for w, share, alpha in ((0.0, 0, 1), (0.25, 0.5, 1), (0.53, 1, 1), (0.54, 1, 0), (1.0, 1, 0)):
        forms.append((mesh["arm_l_down"], {"ParamWave": w},
                      turns(pts, lift_weight, LIFT * share, unit("arm_l_down", ARMLET)) if share else [], alpha))
    pts = points("arm_l_wave")
    elbow, wrist = unit("arm_l_wave", CREASE), unit("arm_l_wave", WRIST)
    for w, share, alpha in ((0.0, 1, 0), (0.52, 1, 0), (0.53, 1, 1), (0.75, 0.35, 1), (1.0, 0, 1)):
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            bend = s * (SWING_OUT if s > 0 else -SWING_IN)
            ops = []
            if bend:
                ops += turns(pts, hand_weight, bend * HAND_LAG, wrist)
            if bend + UNFOLD * share:
                ops += turns(pts, forearm_weight, bend + UNFOLD * share, elbow)
            forms.append((mesh["arm_l_wave"], {"ParamWave": w, "ParamWaveSwing": s}, ops, alpha))

    def batch(name, changes, size=24):
        for i in range(0, len(changes), size):
            p2l.edit(name, changes=changes[i:i + size])

    batch("keyform_apply", [{"op": "seed", "target": t, "key": k} for t, k, _, _ in forms])
    # PSD2Live 3.14 silently drops the first rig_deform on a freshly seeded key: spend it on a nudge nobody can see.
    for t, k, ops, _ in forms:
        if ops:
            p2l.edit("rig_deform", changes=[{"target": t, "key": k, "operations": [{"type": "translate", "delta": [0, 1e-5]}]}])
    # A rig_deform change holds 16 operations, so long lists continue in a second change on the same key.
    for t, k, ops, _ in forms:
        for i in range(0, len(ops), 16):
            p2l.edit("rig_deform", changes=[{"target": t, "key": k, "operations": ops[i:i + 16]}])
    batch("keyform_apply", [{"op": "set", "target": t, "key": k, "channels": {"opacity": float(a)}} for t, k, _, a in forms])
    p2l.edit("motion_put", clip=wave_clip())
