"""Cut and fit the rest outfit around the FK skeleton."""

from math import sin, cos, pi, tau
from studio import Fibres, g, grid, line, loft, mesh, mix, oval, paint, sides, smooth


def spine(x, y, z):
    low = smooth((z - 906) / 165)
    high = smooth((z - 1080) / 176)
    return [("Hips", 1 - low), ("Spine", low - high), ("Chest", high)]


def rib(count, depth, offset=0):
    def point(a, j, p):
        x, y, z = p
        dr = depth * cos(count * a)
        return x + sin(a) * dr, y - cos(a) * dr, z - offset * cos(a)

    return point


def upper(skin, wool, ribbing, shirt, ivory):
    def throat(x, y, z):
        t = smooth((z - 1380) / 105)
        u = smooth((z - 1460) / 84)
        return [("Chest", 1 - t), ("Neck", t - u), ("Head", u)]

    loft(
        "Neck",
        skin,
        throat,
        [
            (1325, 0, 6, 94, 79),
            (1370, 0, 6, 90, 78),
            (1420, 0, 7, 81, 76),
            (1498, 0, 9, 89, 83),
            (1550, 0, 6, 95, 82),
        ],
    )

    def drape(a, j, p):
        x, y, z = p
        dr = (3 * sin(11 * a + z * 0.011) + 2 * sin(17 * a - z * 0.009)) * g(
            z - 1000, 160
        )
        dr += sin(3 * a + 0.038 * z) * 5 * g(z - 962, 85)
        return (
            x + dr * sin(a),
            y - dr * cos(a),
            z
            - cos(a) * 38 * smooth((z - 1270) / 102)
            + 7 * sin(3 * a) * g(z - 950, 90),
        )

    loft(
        "Jumper • lambswool",
        wool,
        spine,
        [
            (882, 0, 0, 188, 133),
            (906, 0, 0, 199, 146),
            (920, 0, 0, 211, 153),
            (945, 0, -4, 219, 156),
            (966, 0, -6, 213, 151),
            (981, 0, -9, 206, 147),
            (1003, 0, -12, 211, 148),
            (1040, 0, -11, 203, 145),
            (1120, 0, -7, 196, 141),
            (1190, 0, -4, 205, 147),
            (1268, 0, -2, 219, 143),
            (1314, 0, 0, 231, 134),
            (1338, 0, 1, 220, 126),
            (1356, 0, 0, 184, 119),
            (1372, 0, 0, 117, 109),
            (1375, 0, 0, 96, 98),
        ],
        n=96,
        detail=drape,
        repeat=312,
    )
    loft(
        "Jumper • waistband",
        ribbing,
        spine,
        [
            (863, 0, 0, 193, 138),
            (865, 0, 0, 200, 144),
            (874, 0, 0, 203, 147),
            (906, 0, 0, 205, 149),
            (920, 0, 0, 204, 148),
            (924, 0, 0, 196, 139),
        ],
        n=384,
        detail=rib(96, 1.25),
        sub=0,
        repeat=260,
    )
    loft(
        "Jumper • crew neck",
        ribbing,
        "Chest",
        [
            (1362, 0, 0, 130, 118),
            (1366, 0, 0, 135, 121),
            (1374, 0, 0, 127, 117),
            (1396, 0, 0, 102, 99),
            (1402, 0, 0, 97, 96),
            (1401, 0, 0, 92, 92),
        ],
        n=320,
        sub=0,
        detail=rib(80, 1.1, 38),
        repeat=280,
    )
    loft(
        "Shirt • button band",
        shirt,
        "Chest",
        [
            (1372, 0, 0, 98, 100),
            (1394, 0, 1, 95, 95),
            (1416, 0, 2, 91, 88),
            (1429, 0, 2, 90, 87),
            (1432, 0, 2, 84, 81),
        ],
        detail=rib(0, 0, 24),
    )
    oval("Pearl button", ivory, (0, -96, 1378), (5, 2.7, 5), "Chest")
    for s, side in sides:

        def collar(u, v):
            # The inner edge rolls over the band, with a turned-out point.
            top = mix((9, -89, 1408), (87, -22, 1424), u)
            tip = mix((57, -115, 1338), (110, -55, 1380), u)
            x, y, z = mix(top, tip, v)
            return (
                s * (x + 10 * sin(pi * u)),
                y - 20 * sin(pi * u) - 7 * sin(pi * v),
                z + 8 * sin(pi * u),
            )

        pts = [collar(i / 24, j / 18) for j in range(19) for i in range(25)]
        o = mesh(
            "Shirt • collar" + side,
            shirt,
            pts,
            grid(25, 19, False, flip=s > 0),
            "Chest",
        )
        m = o.modifiers.new("Fold", "SOLIDIFY")
        m.thickness = 0.003
        b = o.modifiers.new("Rolled edge", "BEVEL")
        b.width = 0.0013
        b.segments = 3
        sprig = Fibres()
        for j in range(3):
            for i in range(4):
                a = 0.10 + 0.23 * i + 0.09 * (j % 2)
                h = 0.2 + 0.3 * j
                sprig.add(
                    [collar(a + 0.04 * t, h + 0.11 * t) for t in [-1, 0, 1]], 0.52
                )
                for k in [-1, 1]:
                    for d in [0, 0.075]:
                        sprig.add(
                            [
                                collar(a + 0.067 * k * t, h + d - 0.074 * t)
                                for t in [0, 0.45, 1]
                            ],
                            [0.4, 1.55, 0.14],
                        )
        sprig.finish("Shirt • wheat print" + side, ivory, "Chest")

        def arm(x, y, z):
            top = smooth((z - 984) / 120)
            shoulder = smooth((z - 1260) / 128) * smooth((245 - abs(x)) / 97)
            return [
                ("Forearm" + side, 1 - top),
                ("UpperArm" + side, top - shoulder),
                ("Chest", shoulder),
            ]

        def folds(a, j, p):
            x, y, z = p
            dr = 2.7 * sin(9 * a + 0.012 * z) * g(z - 971, 129)
            return (
                x + dr * sin(a),
                y - dr * cos(a),
                z
                + 12 * sin(2 * a + z * 0.039) * g(z - 1027, 127)
                - s * 13 * sin(a) * smooth((1345 - z) / 40)
                - 22 * cos(a) * smooth((z - 1240) / 90),
            )

        loft(
            "Jumper • sleeve" + side,
            wool,
            arm,
            [
                (z, s * x, y, w, w * 0.99)
                for z, x, y, w in [
                    (882, 303, -36, 51),
                    (896, 302, -32, 63),
                    (917, 300, -30, 74),
                    (930, 298, -28, 70),
                    (944, 297, -26, 61),
                    (960, 295, -24, 65),
                    (982, 291, -19, 72),
                    (1026, 281, -13, 74),
                    (1042, 280, -7, 66),
                    (1056, 276, -4, 78),
                    (1074, 272, -3, 79),
                    (1098, 268, 0, 68),
                    (1145, 258, 0, 75),
                    (1227, 238, 1, 81),
                    (1295, 214, 0, 83),
                    (1326, 186, 1, 71),
                    (1344, 157, 1, 54),
                    (1349, 116, 0, 28),
                ]
            ],
            detail=folds,
            repeat=312,
        )
        loft(
            "Jumper • cuff" + side,
            ribbing,
            arm,
            [
                (z, s * x, y, w, w)
                for z, x, y, w in [
                    (834, 306, -42, 46),
                    (838, 306, -42, 52),
                    (851, 305, -40, 53),
                    (890, 302, -35, 57),
                    (903, 300, -33, 56),
                    (908, 300, -32, 49),
                ]
            ],
            n=160,
            detail=rib(40, 1.2),
            sub=0,
            repeat=260,
        )
        loft(
            "Shirt • cuff" + side,
            shirt,
            arm,
            [
                (z, 306 * s, -42, w, w)
                for z, w in [(816, 44), (819, 49), (827, 49), (855, 46)]
            ],
        )
        oval(
            "Cuff button" + side,
            ivory,
            (306 * s, -91, 827),
            (5, 2, 5),
            "Forearm" + side,
        )
        hand(s, side, skin)


def hand(s, side, skin):
    def wrist(x, y, z):
        t = smooth((z - 799) / 48)
        return [("Forearm" + side, t), ("Hand" + side, 1 - t)]

    loft(
        "Palm" + side,
        skin,
        wrist,
        [
            (z, x * s, y, w, d)
            for z, x, y, w, d in [
                (728, 307, -60, 24, 43),
                (740, 310, -60, 30, 54),
                (775, 310, -57, 34, 54),
                (804, 308, -49, 32, 45),
                (826, 306, -42, 31, 37),
                (857, 304, -40, 34, 37),
            ]
        ],
    )
    loft(
        "Thumb" + side,
        skin,
        "Hand" + side,
        [
            (z, x * s, y, w, w * 1.1)
            for z, x, y, w in [
                (719, 280, -130, 5),
                (724, 279, -129, 14),
                (743, 283, -122, 17),
                (773, 290, -102, 22),
                (785, 294, -89, 20),
                (795, 302, -79, 12),
            ]
        ],
        n=24,
    )
    for i, h in enumerate([670, 662, 668, 682]):
        y = -99 + 26 * i
        loft(
            "Finger %d" % (i + 1) + side,
            skin,
            "Hand" + side,
            [
                (z, s * x, y + dy, w, w * 0.82)
                for z, x, dy, w in [
                    (h, 289, 6, 6),
                    (h + 5, 289, 5, 13),
                    (h + 21, 302, 3, 15),
                    (h + 44, 311, 1, 16),
                    (743, 312, 0, 17),
                    (756, 310, 0, 17),
                ]
            ],
            n=24,
        )


def trousers(denim, trim, stitch):
    for s, side in sides:

        def leg(x, y, z):
            t = smooth((z - 417) / 147)
            u = smooth((z - 775) / 128)
            return [("Shin" + side, 1 - t), ("Thigh" + side, t - u), ("Hips", u)]

        def crease(a, j, p):
            x, y, z = p
            dr = 2 * sin(7 * a + z * 0.011)
            drop = 12 * sin(2 * a + z * 0.053) * g(z - 200, 90) + 11 * sin(
                2 * a + z * 0.038
            ) * g(z - 482, 74)
            # Ease from a round leg at the crotch to half the seat.
            t = smooth((z - 700) / 94)
            if t:
                b = (a * s + pi / 2) % tau
                # Half ellipse from the front seam, round the outside to the back seam.
                if b < pi / 2:
                    tx, ty = 0, -137 * b / (pi / 2)
                elif b < 1.5 * pi:
                    tx, ty = 199 * sin(b - pi / 2), -137 * cos(b - pi / 2)
                else:
                    tx, ty = 0, 137 * (tau - b) / (pi / 2)
                x = x * (1 - t) + s * (tx - 6 * g(tx, 40)) * t
                y = y * (1 - t) + ty * t
            return x + dr * sin(a) * (1 - t), y - dr * cos(a) * (1 - t), z + drop

        profile = [
            (z, x * s, y, w, d)
            for z, x, y, w, d in [
                (117, 133, 1, 67, 72),
                (145, 132, 0, 74, 77),
                (164, 131, -2, 79, 82),
                (188, 130, -4, 72, 78),
                (203, 130, -4, 78, 81),
                (229, 129, -5, 73, 75),
                (281, 128, -8, 75, 78),
                (352, 125, -11, 81, 82),
                (419, 121, -14, 78, 80),
                (457, 120, -15, 78, 81),
                (477, 119, -18, 83, 88),
                (493, 118, -16, 78, 84),
                (517, 117, -16, 85, 88),
                (545, 115, -16, 82, 90),
                (608, 111, -11, 88, 99),
                (671, 107, -7, 95, 111),
                (721, 103, 0, 100, 121),
                (748, 101, 1, 101, 124),
                (777, 101, 4, 101, 130),
                (820, 102, 5, 102, 135),
                (863, 102, 5, 101, 134),
                (912, 98, 4, 98, 128),
            ]
        ]
        loft(
            "Jeans • straight cut" + side,
            denim,
            leg,
            profile,
            detail=crease,
            repeat=176,
        )
        loft(
            "Jeans • turn-up" + side,
            trim,
            leg,
            [
                (z, s * 133, 0, r, r + 4)
                for z, r in [
                    (102, 71),
                    (105, 77),
                    (112, 77),
                    (146, 77),
                    (153, 75),
                    (154, 69),
                ]
            ],
            repeat=176,
        )

        def pocket(u, v):
            x = 98 + 52 * u * (1 - 0.14 * v)
            z = 859 - 57 * v - 15 * v * (1 - abs(u)) - 6 * u
            return s * x, 140 * (1 - (x / 199) ** 2) ** 0.5, z

        patch = mesh(
            "Jeans • pocket" + side,
            trim,
            [pocket(i / 10 - 1, j / 12) for j in range(13) for i in range(21)],
            grid(21, 13, False, flip=s < 0),
            leg,
        )
        patch.modifiers.new("Edge", "SOLIDIFY").thickness = 0.002
        seam = Fibres(7)
        seam.add(
            [
                pocket(u, v)
                for u, v in [
                    (-0.94, 0.03),
                    (-0.94, 0.93),
                    (0, 0.94),
                    (0.94, 0.93),
                    (0.94, 0.03),
                ]
            ],
            0.96,
        )
        for offset in [0, 5]:
            seam.add(
                [
                    (s * 133 + 77 * sin(a * 0.1), -81 * cos(a * 0.1), 112 + offset)
                    for a in range(64)
                ],
                0.82,
            )
        for k in [-0.04, 0.04]:
            seam.add(
                [
                    crease(s * (pi / 2 + k), j, (x + s * w * cos(k), y + d * sin(k), z))
                    for j, (z, x, y, w, d) in enumerate(profile)
                ],
                1.18,
            )
        seam.finish("Gold topstitch" + side, stitch, leg)


def shoes(ivory):
    leather = paint("Chestnut • leather", (0.225, 0.071, 0.032), 0.39, grain=90)
    accent = paint("Chestnut • suede", (0.116, 0.035, 0.019), 0.59, 0.21, grain=125)
    rubber = paint("Gum rubber", (0.049, 0.026, 0.019), 0.65)
    brass = paint("Oxidised brass", (0.47, 0.215, 0.067), 0.33, metal=0.72)
    for s, side in sides:
        bone = "Foot" + side

        def point(x, y, z):
            return s * (134 + x - 0.134 * y), y, z

        def shoe(a, j, p):
            x, y, z = p
            return point(x * (1 - 0.00075 * y), y, z)

        def panel(name, mat, rows):
            loft(
                name + side,
                mat,
                bone,
                [(z, 0, y, w, d) for z, y, w, d in rows],
                detail=shoe,
            )

        panel(
            "Outsole",
            rubber,
            [
                (0, -46, 65, 133),
                (0, -46, 73, 142),
                (6, -46, 75, 145),
                (12, -46, 75, 145),
                (15, -46, 72, 142),
            ],
        )
        panel(
            "Foxing",
            ivory,
            [
                (8, -46, 74, 143),
                (10, -46, 76, 146),
                (30, -46, 76, 147),
                (36, -46, 75, 146),
                (38, -46, 69, 141),
            ],
        )
        panel(
            "Oxford",
            leather,
            [
                (29, -46, 72, 141),
                (37, -46, 73, 142),
                (56, -46, 70, 138),
                (70, -38, 68, 128),
                (80, -20, 65, 107),
                (106, -1, 61, 84),
                (136, 9, 58, 74),
                (140, 10, 49, 66),
            ],
        )
        panel(
            "Welt",
            accent,
            [
                (33, -46, 74, 142),
                (35, -46, 75, 144),
                (41, -46, 74, 144),
                (41, -46, 71, 141),
            ],
        )
        laces = Fibres(8)
        for j in range(4):
            y = -124 + j * 13
            z = 82 + j * 8
            for d in [-1, 1]:
                oval(
                    "Eyelet" + side,
                    brass,
                    point(29 * d, y, z - 5),
                    (6, 6, 3.5),
                    bone,
                    n=16,
                )
                laces.add(
                    [
                        point(
                            29 * d * (1 - 2 * t),
                            y + 11 * t,
                            z + 5 * sin(pi * t) + 7 * t + 2 * d,
                        )
                        for t in [0, 0.18, 0.5, 0.82, 1]
                    ],
                    2.8,
                )
        laces.finish("Laces" + side, ivory, bone)


def dress():
    skin = paint("Skin • hands", (0.64, 0.288, 0.175), 0.52, grain=100)
    wool = paint("Moss • wool", (0.026, 0.064, 0.038), 0.73, 0.105, cloth=0.0018)
    ribbing = paint("Moss • rib", (0.021, 0.048, 0.031), 0.69, 0.10, cloth=0.0013)
    shirt = paint("Claret • poplin", (0.205, 0.034, 0.045), 0.54, 0.12, grain=175)
    ivory = paint("Parchment", (0.86, 0.742, 0.542), 0.51)
    denim = paint("Midnight • denim", (0.012, 0.029, 0.066), 0.69, 0.065, cloth=0.00075)
    trim = paint("Indigo • reverse", (0.034, 0.071, 0.123), 0.66, 0.14, cloth=0.0008)
    stitch = paint("Flax", (0.39, 0.201, 0.078), 0.55)
    upper(skin, wool, ribbing, shirt, ivory)
    trousers(denim, trim, stitch)
    shoes(ivory)
