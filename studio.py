"""Shared mesh and shading tools. Author in mm, store in metres."""

import bpy
from math import cos, sin, pi, tau, exp, dist
from mathutils import Vector
from pathlib import Path
from random import Random

rng = Random(71190)
sides = [(-1, ".R"), (1, ".L")]
rig = None
group = None


def clamp(x):
    return max(0, min(1, x))


def smooth(x):
    u = clamp(x)
    return u * u * (3 - 2 * u)


def g(x, w):
    return exp(-((x / w) ** 2))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def xyz(p):
    return Vector(p) * 0.001


def link(obj):
    group.objects.link(obj)
    return obj


def paint(name, rgb, rough=0.48, sheen=0, metal=0, tone=False, grain=0, cloth=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Sheen Weight"].default_value = sheen
    bs.inputs["Metallic"].default_value = metal

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = x, y
        return n

    if tone:
        c = node("VertexColor", -580, 480)
        c.layer_name = "Tone"
        tree.links.new(c.outputs["Color"], bs.inputs["Base Color"])
    if grain or cloth:
        tex = node("TexCoord", -1150, 0)
        if cloth:
            path = Path(__file__).resolve().parent / "textiles/caban_disp_1k.jpg"
            pic = bpy.data.images.get(path.name) or bpy.data.images.load(str(path))
            pic.colorspace_settings.name = "Non-Color"
            if not pic.packed_file:
                pic.pack()
                pic.filepath_raw = "//textiles/caban_disp_1k.jpg"
                pic.packed_files[0].filepath = pic.filepath
            n = node("TexImage", -720, 0)
            n.image = pic
            tree.links.new(tex.outputs["UV"], n.inputs[0])
            signal = n.outputs[0]
        else:
            n = node("TexNoise", -720, 0)
            n.inputs["Scale"].default_value = grain
            n.inputs["Detail"].default_value = 2
            tree.links.new(tex.outputs["Generated"], n.inputs[0])
            signal = n.outputs["Fac"]
        bump = node("Bump", -360, -80)
        bump.inputs["Strength"].default_value = 0.55 if cloth else 0.24
        bump.inputs["Distance"].default_value = cloth or 0.00032
        tree.links.new(signal, bump.inputs["Height"])
        tree.links.new(bump.outputs[0], bs.inputs["Normal"])
    return mat


def skin_material(name, rgb):
    mat = paint(name, rgb, 0.5, tone=True, grain=185)
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Subsurface Weight"].default_value = 0.14
    p.inputs["Subsurface Scale"].default_value = 0.003
    return mat


def drive(value, control):
    f = value.driver_add("value").driver
    f.type = "AVERAGE"
    var = f.variables.new()
    var.type = "SINGLE_PROP"
    var.targets[0].id = rig
    var.targets[0].data_path = '["' + control + '"]'


def morph(obj, control, points):
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name=control, from_mix=False)
    key.data.foreach_set("co", [n * 0.001 for p in points for n in p])
    drive(key, control)


def attach(obj, bone, points):
    obj.parent = rig
    if isinstance(bone, str):
        obj.vertex_groups.new(name=bone).add(range(len(points)), 1, "REPLACE")
    else:
        batches = {}
        for i, p in enumerate(points):
            for name, w in bone(*p):
                if w > 0:
                    batches.setdefault((name, round(w, 4)), []).append(i)
        for (name, w), indices in batches.items():
            vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            vg.add(indices, w, "REPLACE")
    mod = obj.modifiers.new("Pose", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True


def mesh(name, mat, pts, faces, bone="Head", tone=None, sub=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata([xyz(p) for p in pts], [], faces)
    data.materials.append(mat)
    data.polygons.foreach_set("use_smooth", [True] * len(faces))
    if tone:
        c = data.color_attributes.new(name="Tone", type="FLOAT_COLOR", domain="POINT")
        c.data.foreach_set("color", [v for col in tone for v in (*col, 1)])
    obj = link(bpy.data.objects.new(name, data))
    attach(obj, bone, pts)
    if sub:
        m = obj.modifiers.new("Tailoring", "SUBSURF")
        m.use_limit_surface = False
        m.quality = 1
        m.render_levels = m.levels = sub
    return obj


def grid(n, rows, wrap=True, caps=False, flip=False):
    f = []
    for j in range(rows - 1):
        for i in range(n if wrap else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    if caps:
        f.extend([tuple(reversed(range(n))), tuple(range(n * (rows - 1), n * rows))])
    return [p[::-1] for p in f] if flip else f


def loft(name, mat, bone, profile, n=64, sub=2, detail=None, repeat=0):
    pts = []
    for j, (z, x, y, rx, ry) in enumerate(profile):
        for i in range(n):
            a = tau * i / n
            p = (x + rx * sin(a), y - ry * cos(a), z)
            pts.append(detail(a, j, p) if detail else p)
    obj = mesh(name, mat, pts, grid(n, len(profile), caps=True), bone, sub=sub)
    if repeat:
        uv = obj.data.uv_layers.new()
        width = tau * max((r[3] + r[4]) / 2 for r in profile)
        # Measure courses along the fabric, including the horizontal shoulder
        # run and the return at the top of a rolled cuff.
        courses = [0.0]
        for lower, upper in zip(profile, profile[1:]):
            length = dist(lower[:3], upper[:3])
            taper = ((upper[3] - lower[3]) + (upper[4] - lower[4])) * 0.5
            courses.append(courses[-1] + (length**2 + taper**2) ** 0.5)
        # Integer stitch tiles close across the seam.
        tiles = max(1, round(width / repeat))
        for poly in obj.data.polygons:
            for l in poly.loop_indices:
                j, i = divmod(obj.data.loops[l].vertex_index, n)
                if i == 0 and poly.index % n == n - 1:
                    i = n
                uv.data[l].uv = (i / n * tiles, courses[j] / repeat)
    return obj


def oval(name, mat, center, radii, bone="Head", n=32, tilt=0):
    pts = []
    for j in range(1, 20):
        a = pi * (j / 20 - 0.5)
        for i in range(n):
            b = tau * i / n
            x, y, z = (
                radii[0] * cos(a) * sin(b),
                -radii[1] * cos(a) * cos(b),
                radii[2] * sin(a),
            )
            pts.append(
                Vector(center)
                + Vector(
                    (x * cos(tilt) - z * sin(tilt), y, z * cos(tilt) + x * sin(tilt))
                )
            )
    return mesh(name, mat, pts, grid(n, 19, caps=True), bone)


class Fibres:
    """Bundle tubes into one object per groom, seam or accessory."""

    def __init__(self, n=6):
        self.n = n
        self.pts = []
        self.faces = []
        self.tone = []

    def add(self, path, radius, color=None):
        pts = list(map(Vector, path))
        k = len(self.pts)
        ref = Vector((0, -1, 0))
        for j, p in enumerate(pts):
            axis = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            if abs(axis.dot(ref)) > 0.999:
                ref = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 0, 1))
            ortho = axis.cross(ref).normalized()
            ref = ortho.cross(axis).normalized()
            r = radius[j] if isinstance(radius, list) else radius
            for i in range(self.n):
                a = tau * i / self.n
                self.pts.append(p + (cos(a) * ref + sin(a) * ortho) * r)
                if color:
                    self.tone.append(color)
                if j:
                    a = k + j * self.n + i
                    b = k + j * self.n + (i + 1) % self.n
                    self.faces.append((a - self.n, b - self.n, b, a))

    def finish(self, name, mat, bone="Head"):
        return mesh(name, mat, self.pts, self.faces, bone, self.tone)


def line(name, mat, path, radius, bone="Head"):
    t = Fibres(10)
    t.add(path, radius)
    return t.finish(name, mat, bone)
