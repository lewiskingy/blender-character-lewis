"""Lewis portrait. Facial relief and the groom share the same fitted surface."""

from studio import (
    Fibres,
    clamp,
    g,
    grid,
    line,
    mesh,
    mix,
    morph,
    oval,
    paint,
    rng,
    sides,
    skin_material,
    smooth,
)
from math import sin, cos, pi, tau, sqrt, asin
from mathutils import Vector
from functools import lru_cache

# Chin through crown, with independent front and occipital silhouette.
# Height, half breadth, front depth, rear extent.
sections = [
    (1446, 3, 89, -85),
    (1450, 42, 119, -53),
    (1461, 74, 134, -19),
    (1483, 104, 137, 36),
    (1510, 122, 141, 88),
    (1545, 129, 133, 123),
    (1588, 132, 135, 146),
    (1625, 132, 136, 153),
    (1660, 135, 144, 151),
    (1702, 132, 140, 141),
    (1736, 119, 120, 122),
    (1764, 92, 91, 100),
    (1781, 55, 53, 65),
    (1788, 2, 0, 6),
]


@lru_cache(maxsize=2048)
def section(z):
    for j in range(1, len(sections)):
        if z <= sections[j][0]:
            break
    a, b, c, d = [
        sections[max(0, min(len(sections) - 1, i))] for i in range(j - 2, j + 2)
    ]
    dz = c[0] - b[0]
    t = clamp((z - b[0]) / dz)
    return tuple(
        b[i]
        + (c[i] - b[i]) * smooth(t)
        + dz
        * t
        * (1 - t)
        * ((1 - t) * (c[i] - a[i]) / (c[0] - a[0]) - t * (d[i] - b[i]) / (d[0] - b[0]))
        for i in range(1, 4)
    )


def relief(x, z):
    x = abs(x)
    eye = g(x - 56, 41)
    brow = g(z - 1644 - 6 * g(x - 63, 27), 16)
    depth = 14 * eye * brow - 17 * eye * g(z - 1613, 27)
    depth += 14 * g(x - 79, 38) * g(z - 1574, 30)
    depth += 5 * g(x, 55) * g(z - 1518, 27) + 6 * g(x, 44) * g(z - 1470, 18)
    # Bridge, projecting tip, wings and columella
    depth += 24 * g(x, 19) * g(z - 1594, 47) + 15 * g(x, 22) * g(z - 1572, 30)
    depth += g(x, 24) * (
        17 * g(z - 1555, 20) + 12 * g(((z - 1555) / 16) ** 2, 1)
    ) + 21 * g(x - 25, 12) * g(z - 1552, 11)
    depth -= 4 * g(x - 16, 6) * g(z - 1545, 5)
    depth += 1.6 * g(x - 6, 3) * g(z - 1531, 9)
    depth += 4.2 * g(x, 39) * g(z - 1514, 7) + 5 * g(x, 36) * g(z - 1505, 6)
    depth -= 3 * g(x - 55, 7) * g(z - 1515, 6)
    depth -= 2.35 * g(x - 9 - (z - 1651) * 0.18, 3) * g(z - 1657, 16)
    # Long forehead crease, small smile folds and a flatter plane under the lip.
    depth -= 1.15 * g(z - 1681 - 2 * sin(0.076 * x), 2.4) * g(x, 74)
    depth -= 0.72 * g(z - 1696 - 1.6 * sin(0.09 * x), 2.3) * g(x, 61)
    depth -= 3.2 * g(x - 49 + 0.48 * (z - 1534), 5.5) * g(z - 1532, 23)
    depth -= 3.1 * g(z - 1495, 6) * g(x, 30)
    return depth


def surface(a, z):
    r, f, b = section(z)
    x = r * sin(a)
    c = cos(a)
    depth = (f - b) * 0.5 + c * (f + b) * 0.5
    if c > 0:
        depth += c * (1 - c * c) * (28 + 18 * g(z - 1490, 45)) * g(
            z - 1560, 145
        ) + relief(x, z) * smooth(c * 2)
    return x, -depth, z


def front(x, z):
    return surface(asin(max(-1, min(1, x / section(z)[0]))), z)[1]


def smile(p):
    x, y, z = p
    strength = smooth((-y - 70) / 35)
    corner = strength * g(abs(x) - 54, 30) * g(z - 1514, 24)
    return (
        x + corner * x * 0.12,
        y - 5 * strength * g(abs(x) - 72, 29) * g(z - 1560, 31),
        z + corner * (4 + 8 * min(1, (abs(x) / 55) ** 2) + x * 0.046),
    )


def beard(a, z):
    x = abs(sin(a)) * section(z)[0]
    jaw = 1486 + 0.0064 * x * x + 3 * sin(x * 0.09)
    sides = smooth((jaw - z + 6) / 22) * smooth((x - 23) / 28)
    burn = (
        smooth((abs(a) - 0.94) * 14)
        * smooth((1.44 - abs(a)) * 12)
        * smooth((1631 - z) / 32)
    )
    goatee = smooth((1498 - z + 5 * g(x, 17)) / 14)
    tash = (
        smooth((1539 - z - 9 * g(x, 15) - 0.004 * x * x) / 6)
        * smooth((z - 1515 + 4 * g(x - 43, 10)) / 5)
        * smooth((63 - x) / 11)
    )
    return max(tash, goatee, burn, sides) * smooth((1.56 - abs(a)) * 4)


peach = (0.67, 0.278, 0.193)
blush = (0.735, 0.196, 0.147)


def complexion(a, z, x):
    x = abs(x)
    col = mix(
        peach,
        blush,
        clamp(
            0.82 * g(x - 82, 33) * g(z - 1572, 26) + 0.86 * g(x, 33) * g(z - 1558, 28)
        )
        * max(0, cos(a)) ** 0.4,
    )
    col = mix(
        col,
        (0.42, 0.151, 0.113),
        0.65 * g(x - 57, 43) * g(z - 1617, 32) * max(0, cos(a)),
    )
    return mix(col, (0.32, 0.217, 0.147), 0.43 * beard(a, z))


def face(skin):
    pts = []
    colors = []
    n = 288
    for z in range(1446, 1789, 2):
        for i in range(n):
            a = (i - n // 2) * tau / n
            p = surface(a, z)
            pts.append(p)
            colors.append(complexion(a, z, p[0]))
    obj = mesh(
        "Lewis • sculpt", skin, pts, grid(n, len(pts) // n, caps=True), tone=colors
    )
    morph(obj, "Smile", map(smile, pts))


def mouth():
    lips = skin_material("Rosewood", (0.52, 0.15, 0.12))
    crease = paint("Lip parting", (0.103, 0.021, 0.016))

    def seam(u):
        return 1510 + 1.5 * u * u + 0.5 * g(abs(u) - 0.25, 0.17)

    for top in (True, False):
        pts = []
        colors = []
        for j in range(11):
            t = j / 10
            for i in range(81):
                u = (i - 40) / 40
                x = 55 * u
                w = max(0.01, 1 - u * u) ** 0.68
                z = seam(u) + w * (
                    0.35 + t * (7 + 2 * g(abs(u) - 0.24, 0.15))
                    if top
                    else -0.35 - 10 * t
                )
                pts.append(
                    (
                        x,
                        front(x, z)
                        - w * (3.5 + 2 * sin(pi * t)) * (1 - t * t)
                        + 0.35 * t,
                        z,
                    )
                )
                col = (0.47, 0.126, 0.103) if top else (0.67, 0.205, 0.163)
                colors.append(mix(col, peach, t**3 * 0.65))
        o = mesh(
            "Cupid bow" if top else "Lower lip",
            lips,
            pts,
            grid(81, 11, False, flip=not top),
            tone=colors,
        )
        morph(o, "Smile", map(smile, pts))
    path = []
    widths = []
    for i in range(101):
        u = i / 50 - 1
        z = seam(u)
        path.append((55 * u, front(55 * u, z) - 3.7 * (1 - u * u) ** 0.68, z))
        widths.append(1.15 - 0.6 * u * u + 0.75 * g(abs(u) - 0.93, 0.07))
    o = line("Smile line", crease, path, widths)
    morph(o, "Smile", (smile(v.co * 1000) for v in o.data.vertices))
    for s, side in sides:
        pts = []
        for j in range(1, 7):
            for i in range(32):
                a = i * tau / 32
                x = s * (19 + 8 * cos(a) * j / 6)
                z = 1544 + j / 6 * 3.1 * sin(a) + 0.17 * (abs(x) - 19)
                pts.append((x, front(x, z) - 0.62, z))
        mesh("Naris" + side, crease, pts, grid(32, 6, caps=True, flip=s > 0)[:-1])


def eyes(skin, hair):
    white = paint("Porcelain", (0.83, 0.785, 0.69), 0.22)
    iris = paint("Storm blue", (0.09, 0.22, 0.29), 0.32, tone=True)
    iris.node_tree.nodes.get("Principled BSDF").inputs[
        "Coat Weight"
    ].default_value = 0.04
    pupil = paint("Ink", (0.003, 0.006, 0.012), 0.27)
    for mat in (iris, pupil):
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Specular IOR Level"].default_value = 0.16
    lash = paint("Umber", (0.107, 0.048, 0.031))
    for s, side in sides:
        # A shallow domed eye under two sliding, profiled lids.
        def eye(u, v, offset=0):
            x = s * (58 + u)
            z = 1612 + v - 1.5 * u / 38
            h = 17.6 - 0.014 * u * u - 0.021 * v * v
            return x, front(x, z) - h - offset, z

        pts = [
            eye(34 * cos(i * tau / 100) * j / 30, 22 * sin(i * tau / 100) * j / 30)
            for j in range(1, 31)
            for i in range(100)
        ]
        mesh("Sclera" + side, white, pts, grid(100, 30, caps=True, flip=s > 0)[:-1])
        pts = []
        colors = []
        spoke = [rng.uniform(0.52, 1.45) for i in range(144)]
        for r in [0.1, 6, 9.6, 10, 10.3, 11, 12.5, 14, 16, 17, 17.8, 18.4, 19]:
            for i, k in enumerate(spoke):
                a = i * tau / len(spoke)
                pts.append(
                    eye(
                        r * cos(a) - 2.1,
                        r * sin(a) + 1,
                        0.7 + 1.65 * (1 - (r / 19) ** 2),
                    )
                )
                t = (k + rng.uniform(-0.22, 0.22)) * (0.77 - 0.28 * sin(a))
                c = mix((0.011, 0.032, 0.049), (0.094, 0.203, 0.265), t * g(r - 15, 4))
                colors.append(
                    (0.003, 0.006, 0.012)
                    if r <= 11
                    else c if r < 17.8 else (0.008, 0.023, 0.036)
                )
        disk = mesh(
            "Iris" + side,
            iris,
            pts,
            grid(144, len(pts) // 144, caps=True, flip=s > 0)[:-1],
            tone=colors,
        )
        disk.data.materials.append(pupil)
        for f in disk.data.polygons:
            if f.index < 5 * 144 or len(f.vertices) > 4:
                f.material_index = 1
        # Small painted glints sit inside the lid envelope.
        for u, v, w in [(-s * 6 - 2, 6, 3.25), (s * 6 - 2, -5, 1.25)]:
            x, y, z = eye(u, v, 2.34)
            oval("Catchlight" + side, white, (x, y, z), (w, 0.64, w), n=16)

        def cheek_lift(vertices):
            for x, y, z in vertices:
                amount = (
                    g(abs(x) - 68, 25) * 2.6 * (1 - smooth((abs(z - 1612) - 17) / 16))
                )
                yield x, y - 0.37 * amount, z + amount

        for top in (True, False):

            def lid(u, t, blink):
                dx = 47 * u
                curve = max(0, 1 - (dx / 32) ** 2) ** 0.72
                v = ((15.6 if top else -13.4) * (1 - blink) - blink * 4) * curve
                dz = v * (1 - t) + t * (36 if top else -40)
                x, y, z = eye(dx, dz)
                base = front(x, z)
                d = base - y + (4.15 if top else 3.45) + 1.05 * g(t - 0.095, 0.10)
                d = (d + sqrt(d * d + 25)) / 2
                edge = max(abs(u), abs(dz) / (36 if top else 40))
                return (
                    x,
                    base
                    - d * (1 - smooth((edge - 0.53) / 0.47))
                    + 0.7 * smooth((edge - 0.79) / 0.15),
                    z,
                )

            pts = []
            closed = []
            colors = []
            for j in range(21):
                t = j / 20
                for i in range(81):
                    u = i / 40 - 1
                    p = lid(u, t, 0)
                    pts.append(p)
                    closed.append(lid(u, t, 1))
                    colors.append(
                        mix(
                            (0.535, 0.196, 0.139),
                            complexion(asin(p[0] / section(p[2])[0]), p[2], p[0]),
                            smooth(t * 1.5),
                        )
                    )
            obj = mesh(
                ("Upper lid" if top else "Lower lid") + side,
                skin,
                pts,
                grid(81, 21, False, flip=(s < 0) == top),
                tone=colors,
            )
            morph(obj, "Blink", closed)
            morph(obj, "Smile", cheek_lift(pts))
            edge = []
            for state in [0, 1]:
                f = Fibres(8)
                f.add(
                    [lid((i / 40 - 1) * 32 / 47, 0, state) for i in range(81)],
                    [
                        (1.6 if top else 0.59) * (0.26 + 0.74 * sin(pi * i / 80) ** 0.5)
                        for i in range(81)
                    ],
                )
                edge.append(f)
            o = edge[0].finish(
                ("Lash" if top else "Waterline") + side,
                lash if top else paint("Sienna" + side, (0.31, 0.095, 0.065)),
            )
            morph(o, "Blink", edge[1].pts)
            morph(o, "Smile", cheek_lift(edge[0].pts))
        brows = Fibres(6)
        for i in range(260):
            u = rng.random()
            x = 23 + 65 * u
            z = (
                1638
                + 6.5 * sin(u * 2.70)
                + s * 1.7
                + 6 * rng.uniform(-1, 1) * (1 - u**3)
            )
            path = []
            for j in range(6):
                t = j / 5
                a = s * (x + 13 * t)
                b = z + t * (9 - 13 * u) + 1.8 * sin(t * pi)
                path.append((a, front(a, b) - 1.8 - 2 * sin(t * pi), b))
            brows.add(
                path,
                [0.35, 1, 1, 0.87, 0.52, 0.08],
                mix((0.285, 0.166, 0.085), (0.63, 0.40, 0.21), rng.random() ** 2),
            )
        obj = brows.finish("Eyebrow" + side, hair)
        morph(
            obj,
            "BrowLift",
            (
                (v.co.x * 1000, v.co.y * 1000, v.co.z * 1000 + 10)
                for v in obj.data.vertices
            ),
        )


def ears():
    rose = (0.685, 0.245, 0.164)
    shell = skin_material("Ear shell", rose)
    fold = paint("Inner cartilage", (0.638, 0.204, 0.128))
    for s, side in sides:

        def local(u, z, d):
            return (
                s * (131 + 0.57 * u + 0.67 * d + 0.16 * z),
                1 + 0.76 * u - 0.65 * d,
                1585 + z,
            )

        pts = []
        cols = []
        # Traverse the back of the ear, roll over the helix and hollow the bowl.
        rings = [
            (0.06, -12),
            (0.64, -10),
            (0.94, -3),
            (1.02, 6),
            (1, 14),
            (0.9, 21),
            (0.77, 21),
            (0.68, 13),
            (0.52, 12),
            (0.33, 6),
            (0.08, 6),
        ]
        for r, d in rings:
            for i in range(64):
                a = tau * i / 64
                u = r * cos(a) * (25 + 5 * sin(a))
                z = r * 40 * sin(a)
                lobe = smooth((-z - 12) / 22)
                pts.append(local(u, z, d + (18 - d) * lobe * 0.54))
                cols.append(
                    mix((0.36, 0.079, 0.054), rose, max(lobe, smooth(r / 0.78)))
                )
        mesh(
            "Pinna" + side,
            shell,
            pts,
            grid(64, len(rings), caps=True, flip=s < 0),
            tone=cols,
            sub=2,
        )
        line(
            "Antihelix" + side,
            fold,
            [
                local(u, z, d)
                for u, z, d in [
                    (1, -23, 12),
                    (9, -11, 15),
                    (12, 3, 15),
                    (9, 15, 16),
                    (2, 20, 15),
                    (-8, 18, 13),
                ]
            ],
            [2, 4, 4.6, 4.8, 4, 1.5],
        )
        oval("Tragus" + side, fold, local(-11, -6, 14), (6, 7, 10))


def groom(hair):
    stubble = Fibres(4)
    for _ in range(25100):
        a = rng.uniform(-1.53, 1.53)
        z = rng.uniform(1449, 1629)
        if rng.random() > beard(a, z):
            continue
        x, y, _ = surface(a, z)
        t = 1 if a > 0 else -1
        v = (Vector(surface(a + 0.0001, z)) - Vector((x, y, z))).normalized()
        w = (Vector(surface(a, z + 0.01)) - Vector((x, y, z))).normalized()
        normal = v.cross(w).normalized()
        tash = abs(x) < 57 and z > 1510
        vec = (
            v * (t * (0.75 if tash else -0.31) + rng.uniform(-0.4, 0.4)) - w
        ).normalized()
        p = Vector((x, y, z))
        length = rng.uniform(2.2, 4.7) * (1.35 if tash else 1)
        col = mix((0.38, 0.23, 0.135), (0.87, 0.77, 0.61), rng.random())
        stubble.add(
            [
                p - normal * 0.36,
                p + normal * 1.35 + vec * length * 0.45,
                p + normal * 1.7 + vec * length,
            ],
            [0.23, 0.345, 0.027],
            col,
        )
    o = stubble.finish("Champagne stubble", hair)
    morph(o, "Smile", (smile(p) for p in stubble.pts))

    def start(a):
        u = abs(a)
        return (
            1748
            + 19 * g(u - 0.61, 0.31)
            - 95 * smooth((u - 0.63) / 0.50)
            - 37 * smooth((u - 1.07) / 0.12)
            + 14 * g(u - 1.47, 0.2)
            - 104 * smooth((u - 1.52) / 0.85)
            + 4 * sin(6 * a)
            + 1.05 * sin(31 * a)
            + 0.85 * sin(56 * a)
        )

    def scalp(a, t, lift=0):
        z = start(a) + (1788 - start(a)) * t
        x, y, z = surface(a, z)
        normal = Vector((x, y, (z - 1632) * 0.85)).normalized()
        return Vector((x, y, z)) + normal * (
            lift * (1 - smooth((t - 0.74) / 0.26)) + 3 * smooth(t * 10) + 11 * t * t
        )

    pts = []
    colors = []
    n = 160
    for j in range(41):
        for i in range(n):
            a = tau * (i / n - 0.5)
            pts.append(scalp(a, j / 40))
            colors.append(
                mix(
                    (0.167, 0.104, 0.073),
                    (0.41, 0.365, 0.32),
                    smooth((abs(a) - 0.85) * 2) * (1 - j / 40),
                )
            )
    mesh(
        "Silver fade",
        hair,
        pts,
        grid(n, 41) + [tuple(range(40 * n, 41 * n))],
        tone=colors,
    )
    locks = Fibres(5)
    for i in range(6800):
        a = rng.uniform(-pi, pi)
        t = rng.random() ** 1.33
        u = abs(a)
        temple = smooth((u - 0.75) * 2)
        l = rng.uniform(0.46, 1.14)
        drift = (0.39 * (1 - temple) + (0.062 if a > 0 else -0.062) * temple) * l
        path = []
        for j in range(7):
            k = j / 6
            h = t + (0.39 * (1 - temple) - 0.17 * temple) * l * k
            height = sin(pi * k) * l * (2 + 8 * (1 - temple)) - 0.6 + 1.8 * k
            path.append(scalp(a + drift * k, max(0, min(1, h)), height))
        col = mix((0.122, 0.067, 0.038), (0.49, 0.33, 0.22), rng.random() ** 2)
        col = mix(col, (0.765, 0.696, 0.612), temple * (1 - t) * rng.uniform(0.38, 1))
        locks.add(path, [r * l for r in (0.28, 0.79, 0.73, 0.62, 0.45, 0.3, 0.03)], col)
    # Taper the receding hairline with short strands that start below the cap.
    for _ in range(1300):
        a = rng.uniform(-1.22, 1.22)
        below = rng.uniform(0, 9)
        direction = rng.uniform(0.04, 0.19)
        path = []
        for i in range(6):
            t = i / 5
            angle = a + t * direction
            z = start(angle) - below + 17 * t
            x, y, z = surface(angle, z)
            normal = Vector((x, y, (z - 1632) * 0.85)).normalized()
            path.append(Vector((x, y, z)) + normal * (-0.2 + 3 * t + 2.9 * sin(t * pi)))
        locks.add(
            path,
            [0.14, 0.25, 0.24, 0.19, 0.13, 0.018],
            mix((0.2, 0.13, 0.082), (0.51, 0.393, 0.31), rng.random()),
        )
    # Trim only the tips of the crown, preserving the placement contract
    # across changes to strand count and direction.
    excess = max(p.z for p in locks.pts) - 1803.4
    for p in locks.pts:
        p.z -= excess * smooth((p.z - 1791) / (12.4 + excess))
    locks.finish("Windswept • salt and pepper", hair)


def portrait():
    skin = skin_material("Peach • warm", peach)
    hair = paint("Honey ash", (0.36, 0.24, 0.16), 0.41, 0.24, tone=True)
    hair.node_tree.nodes.get("Principled BSDF").inputs[
        "Anisotropic"
    ].default_value = 0.38
    face(skin)
    eyes(skin, hair)
    mouth()
    ears()
    groom(hair)
