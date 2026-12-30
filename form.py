"""Body proportions and armature adaptation from the 3.0 rest pose."""

from mathutils import Vector
import numpy as np
import bpy
import studio
from studio import smooth


def fit(v, arm=False, neck=False):
    x, y, z = v.T
    ax = abs(x)

    def ease(t):
        u = np.clip(t, 0.0, 1.0)
        return u * u * (3 - 2 * u)

    if neck:
        sc = 0.655 + ease((z - 1422) / 70) * 0.052
        return np.array(
            [x * sc, y * sc - 6 - ease((z - 1422) / 67) * 14, (z - 1400) * 0.99 + 1509]
        ).T
    if arm:
        z1 = np.interp(
            z, [0, 660, 837, 1050, 1319, 1425], [0, 660, 841, 1122, 1476, 1578]
        )
        y1 = y * 0.87
        x1 = x * 0.92
        hand = ease((z - 752) / 116)
        y1 = y1 * (1 - 0.05 * hand)
        return np.array([x1, y1, z1]).T
    sc = 0.978 - ease((z - 1198) / 144) * ease((208 - ax) / 104) * 0.258
    z1 = np.interp(
        z,
        [0, 100, 493, 865, 990, 1160, 1319, 1370, 1490, 1612, 1740],
        [0, 100, 502, 897, 1023, 1240, 1476, 1513, 1612, 1681, 1774],
    )
    return np.array([x * sc, y * sc, z1]).T


def posepoint(p, name):
    if name == "Gaze":
        return Vector((0, p[1] * 0.001, 1.681))
    if name == "EyeLine":
        return Vector((0, -0.107, 1.681))
    if name == "Crown":
        return Vector((0, 0, 1.8034))
    arm = (abs(p[0]) > 197 and p[2] > 600) or name.startswith(
        ("Hand", "Forearm", "Elbow", "Clavicle", "Curl", "Twist", "Grip", "UpperArm")
    )
    return Vector(fit(np.array([p], dtype=float), arm=arm)[0]) * 0.001


def wardrobe():
    for o in studio.group.objects:
        if o.type != "MESH":
            continue
        arm = any(
            k in o.name.lower() for k in ("sleeve", "cuff", "finger", "palm", "thumb")
        )
        for vertices in [o.data.vertices] + (
            [block.data for block in o.data.shape_keys.key_blocks]
            if o.data.shape_keys
            else []
        ):
            co = np.empty(len(vertices) * 3, np.float32)
            vertices.foreach_get("co", co)
            arr = fit(co.reshape((-1, 3)) * 1000, arm, o.name == "Neck")
            vertices.foreach_set("co", (arr * 0.001).astype(np.float32).ravel())
        o.data.update()
