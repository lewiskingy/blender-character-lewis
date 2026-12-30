"""Tea break. Coordinates in metres, angles in degrees, 24 frames per second."""

from math import sin, cos, pi, radians, sqrt
from mathutils import Vector as V, Quaternion
from studio import sides, smooth
from controls import digits

END = 252
CONTACT = 166
# Lift, hit, new ankle centre and heading. Each support interval is stationary.
STRIDES = {
    -1: [
        (5, 17, -1.69, -0.253, 90),
        (30, 41, -0.73, -0.253, 90),
        (54, 65, -0.119, -0.28, 31),
        (79, 90, -0.14, -0.026, -4),
    ],
    1: [
        (18, 29, -1.21, -0.05, 90),
        (42, 53, -0.30, -0.018, 74),
        (66, 78, 0.14, 0.009, 3),
    ],
}
ANKLE = 0.099
WRIST = V((0.611, -0.056, 0.728))
MUG = WRIST + V((-0.137, -0.07673, -0.0089))
TABLE = MUG.z - 0.071


def q(axis, a):
    return Quaternion(V(axis), radians(a))


def yaw(a):
    return q((0, 0, 1), a)


def pitch(a):
    return q((1, 0, 0), a)


def bank(a):
    return q((0, 1, 0), a)


def curve(f, knots):
    """Shape-preserving cubic interpolation. Ease only at extrema."""
    if f <= knots[0][0]:
        return knots[0][1]
    if f >= knots[-1][0]:
        return knots[-1][1]

    def slope(i):
        if i == 0 or i == len(knots) - 1:
            return 0
        a, b, c = knots[i - 1 : i + 2]
        left = (b[1] - a[1]) / (b[0] - a[0])
        right = (c[1] - b[1]) / (c[0] - b[0])
        return 2 * left * right / (left + right) if left * right > 0 else 0

    for i, ((a, x), (b, y)) in enumerate(zip(knots, knots[1:])):
        if f <= b:
            t = (f - a) / (b - a)
            return (
                x
                + (y - x) * smooth(t)
                + (b - a) * t * (1 - t) * ((1 - t) * slope(i) - t * slope(i + 1))
            )


def shoe(f, s):
    x, y, a = -2.16, -0.15 + 0.102 * s, 90
    p = V((x, y, ANKLE))
    heel = ball = 0.0
    for start, end, x, y, heading in STRIDES[s]:
        dest = V((x, y, ANKLE))
        if f >= end:
            p, a = dest, heading
            heel = (
                -10 * (1 - smooth((f - end) / 3))
                if end < 55
                else -4 * (1 - smooth((f - end) / 3))
            )
            continue
        lift = 20 if 10 < start < 66 else 9
        if f >= start - 4:
            ball = lift * smooth((f - start + 4) / 4)
        if f >= start:
            t = (f - start) / (end - start)
            p = p.lerp(dest, smooth(t))
            p.z += 0.068 * sin(pi * t) ** 1.25
            # Round the planted shoe during the turn.
            if start == 66:
                p.y += 0.070 * sin(pi * t)
            a += (heading - a) * smooth(t)
            ball = lift * (1 - smooth(t / 0.76))
            heel = -(10 if end < 55 else 4) * smooth((t - 0.53) / 0.47)
        break
    # Same reverse-foot pivot chain as the rig. The unrolled forefoot
    # remains fixed as the hindfoot rotates about the ball.
    h = V((0, 0.088998, -ANKLE))
    b = V((s * 0.01467, -0.11247, -ANKLE))
    ankle = p + yaw(a) @ (h + pitch(heel) @ (b - h - pitch(ball) @ b))
    return p, a, heel, ball, ankle


def perform(rig, frame):
    f = frame
    bones = rig.pose.bones

    def c(*points):
        return curve(f, points)

    def ramp(a, b):
        return smooth((f - a) / (b - a))

    def key(b, prop, value):
        setattr(b, prop, value)
        b.keyframe_insert(data_path=prop, frame=f, group=b.name)

    def slider(name, value):
        rig[name] = float(value)
        rig.keyframe_insert(data_path='["' + name + '"]', frame=f, group="Performance")

    def move(name, target):
        b = bones[name]
        key(b, "location", V(target) - b.bone.head_local)

    def turn(name, rot):
        b = bones[name]
        basis = b.bone.matrix_local.to_quaternion()
        local = basis.inverted() @ rot @ basis
        if local.dot(b.rotation_quaternion) < 0:
            local.negate()
        key(b, "rotation_quaternion", local)

    walk = ramp(1, 14) * (1 - ramp(55, 86))
    swing = walk * cos(pi * (f - 17) / 12)
    load = walk * sin(pi * (f - 17) / 12)
    step = sin(pi * (f - 17) / 12) ** 2 * walk
    heading = c((1, 90), (41, 90), (53, 72), (66, 31), (79, 4), (94, 0))
    sitting = c((94, 0), (119, 1), (128, 1), (194, 1), (225, 0))
    x = c(
        (1, -2.16),
        (6, -2.105),
        (17, -1.915),
        (29, -1.45),
        (41, -0.97),
        (53, -0.505),
        (64, -0.227),
        (71, -0.132),
        (78, -0.018),
        (84, 0.049),
        (94, 0),
        (133, 0),
        (155, 0.058),
        (171, 0.056),
        (188, 0),
        (209, -0.022),
        (229, 0),
    )
    y = c(
        (1, -0.15),
        (7, -0.109),
        (17, -0.15),
        (52, -0.15),
        (58, -0.112),
        (68, -0.198),
        (77, -0.096),
        (88, -0.008),
        (95, 0),
        (103, 0.04),
        (116, 0.313),
        (123, 0.351),
        (135, 0.342),
        (192, 0.342),
        (203, 0.307),
        (212, 0.155),
        (224, -0.024),
        (234, 0),
    )
    y -= 0.046 * load
    z = c(
        (1, 0.858),
        (7, 0.846),
        (18, 0.827),
        (51, 0.827),
        (63, 0.824),
        (77, 0.838),
        (90, 0.855),
        (98, 0.851),
        (112, 0.644),
        (121, 0.504),
        (129, 0.515),
        (192, 0.515),
        (201, 0.522),
        (214, 0.683),
        (226, 0.858),
        (234, 0.849),
        (246, 0.856),
    )
    z += 0.027 * step + 0.032 * (1 - sitting)
    lean = c(
        (1, 1),
        (13, 6),
        (46, 5),
        (64, 4),
        (90, 1),
        (96, 3),
        (111, 35),
        (120, 25),
        (135, 4),
        (145, 9),
        (158, 16),
        (168, 15),
        (182, 6),
        (191, 5),
        (204, 39),
        (212, 35),
        (226, -2),
        (234, 3),
        (246, 1),
    )
    sidelean = (
        c((1, 0), (91, 0), (127, -2), (155, 8), (168, 7), (187, 0), (207, -3), (228, 0))
        - 2.6 * load
    )
    twist = c(
        (1, 0),
        (42, 0),
        (56, -12),
        (71, -7),
        (88, 0),
        (130, 0),
        (155, -6),
        (168, -6),
        (186, 3),
        (200, -3),
        (228, 0),
    )
    pelvis = yaw(heading + 5 * swing) @ pitch(0.26 * lean) @ bank(2 * load)
    spine = (
        yaw(0.42 * twist - 4 * swing)
        @ pitch(0.41 * lean)
        @ bank(sidelean * 0.55 - 2 * load)
    )
    breath = sin(f * pi / 39)
    chest = (
        yaw(0.58 * twist - 6 * swing)
        @ pitch(0.33 * lean + 0.7 * breath)
        @ bank(sidelean * 0.45)
    )
    feet = {s: shoe(f, s) for s, side in sides}
    for s, side in sides:
        ankle = feet[s][-1]
        delta = ankle - V((x, y, 0)) - pelvis @ V((s * 0.0978, 0, 0.001))
        z = min(z, delta.z + sqrt(max(0, 0.797**2 - delta.x**2 - delta.y**2)))
    hip = V((x, y, z))
    b = bones["Hips"]
    key(
        b,
        "location",
        b.bone.matrix_local.to_3x3().inverted() @ (hip - b.bone.head_local),
    )
    turn("Hips", pelvis)
    turn("Spine", spine)
    turn("Chest", chest)
    look = c(
        (1, 1),
        (25, 0),
        (35, 21),
        (47, 25),
        (63, -27),
        (81, -14),
        (95, 0),
        (121, -6),
        (130, -3),
        (152, 24),
        (171, 27),
        (182, 15),
        (193, -6),
        (218, 0),
        (234, 14),
        (248, 9),
    )
    nod = c(
        (1, 0),
        (26, 1),
        (41, 13),
        (68, 8),
        (89, 3),
        (109, 18),
        (124, 9),
        (134, 5),
        (150, 26),
        (167, 26),
        (185, 16),
        (195, 11),
        (204, 20),
        (224, -4),
        (235, 5),
        (249, 0),
    )
    for bone, w in [("Neck", 0.36), ("Head", 0.64)]:
        turn(
            bone,
            yaw(w * (look - 0.6 * twist + 5 * swing))
            @ pitch(w * (nod - lean))
            @ bank(-0.57 * w * sidelean),
        )
    key(
        bones["Gaze"],
        "location",
        (
            c(
                (1, 0),
                (21, 0),
                (24, 0.14),
                (38, 0.07),
                (49, -0.09),
                (80, 0),
                (127, 0),
                (131, 0.154),
                (160, 0.106),
                (173, 0.108),
                (186, 0.034),
                (190, -0.076),
                (213, 0),
                (230, 0.067),
                (249, 0),
            ),
            0,
            c(
                (1, 0),
                (21, 0),
                (25, -0.076),
                (55, -0.033),
                (91, 0),
                (112, -0.04),
                (130, -0.01),
                (134, -0.135),
                (161, -0.102),
                (181, -0.09),
                (191, 0),
                (210, -0.017),
                (227, 0.01),
                (249, 0),
            ),
        ),
    )
    slider("Blink", max(1 - smooth(abs(f - i) / 3) for i in [19, 62, 120, 188, 226]))
    slider(
        "Smile",
        c(
            (1, 0.25),
            (42, 0.46),
            (94, 0.24),
            (120, 0.1),
            (138, 0.47),
            (162, 0.19),
            (186, 0.6),
            (207, 0.15),
            (234, 0.81),
            (252, 0.67),
        ),
    )
    slider(
        "BrowLift",
        c(
            (1, 0.13),
            (31, 0.47),
            (61, 0.04),
            (122, 0.09),
            (142, 0.43),
            (165, 0.15),
            (205, 0),
            (229, 0.4),
            (248, 0.18),
        ),
    )
    torso = pelvis @ spine @ chest
    rib = hip + pelvis @ V((0, 0, 0.126)) + pelvis @ spine @ V((0, 0, 0.217))
    for s, side in sides:
        p, a, h, t, ankle = feet[s]
        move("FootIK" + side, p)
        turn("FootIK" + side, yaw(a))
        turn("Heel" + side, pitch(h))
        turn("Ball" + side, pitch(t))
        move(
            "Knee" + side,
            hip
            + yaw(0.65 * heading + 0.35 * a)
            @ V((s * (0.148 + 0.068 * sitting), -0.85, -0.38)),
        )
        reach = ramp(137, 157) * (1 - ramp(169, 189)) if s == 1 else 0
        clav = yaw(-s * (11 * reach + 3 * s * swing)) @ bank(
            -s * (4 * reach + 0.8 * breath)
        )
        turn("Clavicle" + side, clav)
        shoulder = rib + torso @ (
            V((0.03864 * s, 0, 0.236)) + clav @ V((0.14904 * s, 0, 0))
        )
        # Passive pendulum, then the hands lead the descent onto the chair.
        arc = (
            c(
                (1, 4),
                (17, 10),
                (57, 9),
                (88, 5),
                (97, 7),
                (112, 34),
                (122, 39),
                (135, 35),
                (194, 35),
                (207, 48),
                (222, 17),
                (235, 5),
                (252, 5),
            )
            + 19 * s * swing
        )
        dist = 0.619 - 0.114 * sitting - 0.02 * ramp(99, 108) * (1 - ramp(121, 133))
        spread = c(
            (1, 0.105),
            (90, 0.105),
            (112, 0.137),
            (126, 0.042),
            (140, 0.01),
            (193, 0.012),
            (209, 0.1),
            (230, 0.102),
        )
        down = sqrt(dist**2 - spread**2)
        wrist = shoulder + yaw(heading + twist) @ pitch(-arc) @ V(
            (s * spread, 0, -down)
        )
        angle = -arc - 6 - 29 * sitting
        az = heading + twist - 10 * sitting * s
        grip = 0.075 + 0.08 * walk
        if s == 1:
            u = ramp(130, 158)
            target = V(
                (
                    c(
                        (166, WRIST.x),
                        (177, 0.459),
                        (188, 0.295),
                        (200, 0.3),
                        (215, 0.31),
                        (229, 0.29),
                        (252, 0.302),
                    ),
                    c(
                        (166, WRIST.y),
                        (176, -0.061),
                        (188, -0.106),
                        (202, -0.288),
                        (212, -0.376),
                        (228, -0.348),
                        (252, -0.343),
                    ),
                    c(
                        (166, WRIST.z),
                        (177, 0.844),
                        (188, 0.875),
                        (201, 0.84),
                        (212, 0.939),
                        (227, 1.135),
                        (237, 1.098),
                        (252, 1.112),
                    ),
                )
            )
            wrist = wrist.lerp(target, u)
            wrist.x += (0.067 + 0.065 * ramp(144, 152)) * sin(pi * u)
            wrist.z += 0.212 * sin(pi * u)
            wrist.y += 0.106 * sin(pi * u)
            angle += (-90 - angle) * ramp(133, 154)
            az += (0 - az) * ramp(136, 156)
            grip = c(
                (1, 0.15),
                (125, 0.09),
                (151, -0.15),
                (157, -0.14),
                (165, 0.875),
                (252, 0.875),
            )
        else:
            # Right hand settles outside the near knee, without following
            # the left shoulder across the lap during the reach.
            wrist = wrist.lerp(
                V((-0.161, 0.048, 0.666)), ramp(120, 134) * (1 - ramp(191, 201))
            )
        turn("HandIK" + side, yaw(az) @ pitch(angle))
        move("HandIK" + side, wrist)
        pole = shoulder + yaw(heading + twist) @ V(
            (s * (0.32 + 0.12 * reach), 0.4, -0.585)
        )
        move("Elbow" + side, pole)
        # Individual pad contacts on the curved handle, including thumb opposition.
        for digit, mult, closed in zip(
            digits, [0.93, 1.0, 1.0, 0.81, 0.1], [0.885, 0.97, 0.902, 0.765, -0.16]
        ):
            value = grip * mult
            if s == 1:
                value += (closed - 0.875 * mult) * ramp(157, 165)
            slider(digit + side, value)
        if s == 1:
            turn("Thumb.1.L", bank(16 * ramp(153, 165)) @ pitch(-11 * ramp(148, 157)))
