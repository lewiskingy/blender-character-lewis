"""Animation controls, written entirely as native Blender data."""

import bpy
from math import sin, cos, tau, radians
from mathutils import Vector
import studio
from studio import sides, xyz, g, smooth

digits = ["Index", "Middle", "Ring", "Little", "Thumb"]
tips = [670, 662, 668, 682]


def joints(i, s):
    if i == 4:
        return [
            (300 * s, -84, 788),
            (288 * s, -106, 765),
            (283 * s, -122, 743),
            (280 * s, -130, 719),
        ]
    y = -99 + 26 * i
    h = tips[i]
    return [
        (312 * s, y, 741),
        (311 * s, y + 1, h + 44),
        (302 * s, y + 3, h + 21),
        (289 * s, y + 6, h),
    ]


def extend(data, bone):
    hidden = []

    def widget(name, parent, point, tip=None):
        bone(name, parent, point, tip or (point[0], point[1] + 70, point[2]))
        data.edit_bones[name].use_deform = False

    widget("Master", None, (0, 0, 0))
    data.edit_bones["Hips"].parent = data.edit_bones["Master"]
    widget("Gaze", "Head", (0, -420, 1612))
    for s, side in sides:

        def ctl(name, parent, point, tip=None):
            widget(name + side, parent, point, tip)
            return name + side

        hidden.append(ctl("SeatRef", "Hips", (100 * s, 0, 865), (118 * s, -20, 493)))
        clav = "Clavicle" + side
        bone(clav, "Chest", (42 * s, 0, 1319), (204 * s, 0, 1319))
        data.edit_bones["UpperArm" + side].parent = data.edit_bones[clav]
        bone("Toe" + side, "Foot" + side, (149 * s, -115, 0), (159 * s, -189, 0))
        bone("Twist" + side, "Forearm" + side, (292 * s, -23, 944), (306 * s, -41, 837))
        foot = ctl("FootIK", "Master", (134 * s, 0, 99))
        heel = ctl("Heel", foot, (134 * s, 91, 0))
        toe = ctl("Tip", heel, (159 * s, -190, 0))
        ball = ctl("Ball", toe, (149 * s, -115, 0))
        hand = ctl("HandIK", "Master", (306 * s, -41, 837))
        for part, parent in [("Foot", ball), ("Toe", toe), ("Hand", hand)]:
            src = data.edit_bones[part + side]
            hidden.append(ctl("MCH." + part, parent, src.head * 1000, src.tail * 1000))
        for part, name, loc in [
            ("Thigh", "Knee", (118 * s, -510, 493)),
            ("UpperArm", "Elbow", (483 * s, 335, 1050)),
        ]:
            ctl(name, "Master", loc)
            # Rest local X points into the bend plane.
            b = data.edit_bones[part + side]
            bend = b.tail - b.head
            b.align_roll((xyz(loc) - b.head).cross(bend))
        for i, digit in enumerate(digits):
            parent = "Hand" + side
            pts = joints(i, s)
            for j in range(3):
                name = f"{digit}.{j+1}"
                offset = ctl("Curl." + name, parent, pts[j])
                hidden.append(offset)
                bone(name + side, offset, pts[j], pts[j + 1])
                parent = name + side
        thigh = data.edit_bones["Thigh" + side]
        data.edit_bones["SeatRef" + side].roll = thigh.roll
        data.edit_bones["Shin" + side].align_roll(thigh.z_axis)
    return hidden


def prop(rig, name, low=0.0, high=1.0):
    rig[name] = 0.0
    rig.id_properties_ui(name).update(min=float(low), max=float(high), default=0.0)


def drive(owner, path, rig, name, amount=1.0, axis=None):
    d = (
        owner.driver_add(path) if axis is None else owner.driver_add(path, axis)
    ).driver
    v = d.variables.new()
    v.name = "v"
    v.type = "SINGLE_PROP"
    v.targets[0].id = rig
    v.targets[0].data_path = '["' + name + '"]'
    d.expression = f"v*{amount:.9f}"


def shape(kind):
    points = []
    edges = []

    def wire(pts):
        k = len(points)
        points.extend(pts)
        edges.extend((k + i, k + (i + 1) % len(pts)) for i in range(len(pts)))

    if kind == "shoe":
        wire(
            [
                (-0.085, 0.1, -0.095),
                (0.085, 0.1, -0.095),
                (0.093, -0.16, -0.095),
                (0, -0.22, -0.095),
                (-0.093, -0.16, -0.095),
            ]
        )
    else:
        for axis in (range(3) if kind == "orb" else [1 if kind == "eye" else 2]):
            ring = []
            for i in range(32):
                pts = [cos(tau * i / 32), sin(tau * i / 32)]
                pts.insert(axis, 0.0)
                ring.append(pts)
            wire(ring)
    data = bpy.data.meshes.new(kind)
    data.from_pydata(points, edges, [])
    return bpy.data.objects.new("Widget • " + kind, data)


def setup(rig, hidden):
    bones = rig.pose.bones
    for s, side in sides:
        for limb, target, end, pole in [
            ("Shin", "Foot", "Foot", "Knee"),
            ("Forearm", "Hand", "Hand", "Elbow"),
        ]:
            channel = target + "IK" + side
            prop(rig, channel)
            ik = bones[limb + side].constraints.new("IK")
            ik.target = ik.pole_target = rig
            ik.subtarget = "MCH." + target + side
            ik.pole_subtarget = pole + side
            ik.chain_count = 2
            ik.use_stretch = False
            drive(ik, "influence", rig, channel)
            for part in ([end, "Toe"] if target == "Foot" else [end]):
                con = bones[part + side].constraints.new("COPY_ROTATION")
                con.target = rig
                con.subtarget = "MCH." + part + side
                con.target_space = con.owner_space = "POSE"
                drive(con, "influence", rig, channel)
        c = bones["Twist" + side].constraints.new("COPY_ROTATION")
        c.target = rig
        c.subtarget = "Hand" + side
        c.owner_space = c.target_space = "LOCAL"
        c.use_x = c.use_z = False
        c.influence = 0.55
        for i, digit in enumerate(digits):
            prop(rig, digit + side, -0.25, 1.0)
            for j, angle in enumerate([50, 52, 26] if i < 4 else [19, 18, 12]):
                b = bones[f"Curl.{digit}.{j+1}" + side]
                b.rotation_mode = "XYZ"
                drive(
                    b,
                    "rotation_euler",
                    rig,
                    digit + side,
                    radians(angle) * (s if i < 4 else 1),
                    1 if i < 4 else 0,
                )
                if i == 4:
                    drive(
                        b,
                        "rotation_euler",
                        rig,
                        digit + side,
                        -s * radians([23, 8, 4][j]),
                        2,
                    )
    groups = {
        k: rig.data.collections.new(k)
        for k in ("Body", "FK", "Fingers", "IK", "Roll", "Mechanism")
    }
    widgets = {k: shape(k) for k in ("orb", "circle", "shoe", "eye")}
    for b in bones:
        base = b.name.split(".")[0]
        group = "Body"
        if b.name in hidden or base == "Twist":
            group = "Mechanism"
        elif base in digits:
            group = "Fingers"
        elif base in ("Thigh", "Shin", "Foot", "Toe", "UpperArm", "Forearm", "Hand"):
            group = "FK"
        elif base in ("Knee", "Elbow", "HandIK", "FootIK"):
            group = "IK"
        elif base in ("Heel", "Ball", "Tip"):
            group = "Roll"
        for col in list(b.bone.collections):
            col.unassign(b.bone)
        groups[group].assign(b.bone)
        b.bone.color.palette = (
            "THEME04"
            if b.name.endswith(".L")
            else "THEME03" if b.name.endswith(".R") else "THEME09"
        )
        if group in ("IK", "Roll") or base in ("Master", "Gaze", "Hips"):
            icon, size = {
                "Master": ("circle", 0.37),
                "FootIK": ("shoe", 1.0),
                "Gaze": ("eye", 0.085),
                "Hips": ("orb", 0.155),
                "HandIK": ("orb", 0.065),
            }.get(base, ("orb", 0.036))
            b.custom_shape = widgets[icon]
            b.use_custom_shape_bone_size = False
            b.custom_shape_scale_xyz = (size,) * 3
    groups["Mechanism"].is_visible = False
    rig.show_in_front = True
    rig.data.display_type = "OCTAHEDRAL"


def gaze(obj, side):
    """Slide the iris along the same shallow surface used for the sclera."""
    from portrait import front

    s = 1 if side == ".L" else -1
    obj.shape_key_add(name="Basis")
    for axis, delta in [(0, 8), (0, -8), (2, 5), (2, -5)]:
        key = obj.shape_key_add(
            name="Look " + ("+" if delta > 0 else "-") + "XYZ"[axis], from_mix=False
        )

        def depth(x, z):
            u = s * x - 58
            v = z - 1612 + 1.5 * u / 38
            return front(x, z) + 0.014 * u * u + 0.021 * v * v

        for vert in key.data:
            x, y, z = vert.co * 1000
            old = depth(x, z)
            if axis == 0:
                x += delta
            else:
                z += delta
            vert.co = xyz((x, y + depth(x, z) - old, z))
        d = key.driver_add("value").driver
        v = d.variables.new()
        v.type = "TRANSFORMS"
        v.name = "aim"
        t = v.targets[0]
        t.id = studio.rig
        t.bone_target = "Gaze"
        t.transform_space = "LOCAL_SPACE"
        t.transform_type = "LOC_" + "XYZ"[axis]
        d.expression = (
            f"min(1,max(0,aim*{(1 if delta>0 else -1)* (5 if axis==0 else 7)}))"
        )


def correctives():
    for obj in studio.group.objects:
        if obj.name.startswith(("Iris", "Catchlight")):
            gaze(obj, ".L" if ".L" in obj.name else ".R")
        if not obj.name.startswith(
            (
                "Jeans • straight",
                "Jeans • pocket",
                "Jumper • waistband",
                "Jumper • lambswool",
                "Jumper • lambswool • nap",
                "Gold topstitch",
            )
        ):
            continue
        obj.shape_key_add(name="Basis")
        for s, side in sides:
            denim = not obj.name.startswith("Jumper")
            if denim and not obj.name.endswith(side):
                continue
            for bend in (["Seat", "Knee"] if denim else ["Hem"]):
                key = obj.shape_key_add(name=bend + side, from_mix=False)
                for v in key.data:
                    x, y, z = v.co * 1000
                    if bend == "Knee":
                        v.co.y -= 0.009 * g(z - 494, 42) * smooth(-y / 65)
                    elif bend == "Seat":
                        v.co.y -= 0.011 * g(z - 785, 75) * smooth(y / 95)
                    else:
                        w = (
                            smooth((x * s + 60) / 120)
                            * smooth(-y / 87)
                            * smooth((1050 - z) / 150)
                        )
                        v.co.z += 0.064 * w
                        v.co.y -= 0.012 * w
                d = key.driver_add("value").driver
                var = d.variables.new()
                var.name = "angle"
                var.type = "ROTATION_DIFF"
                for t, bone in zip(
                    var.targets,
                    (
                        ["Shin" + side, "Thigh" + side]
                        if bend == "Knee"
                        else ["Thigh" + side, "Hips"]
                    ),
                ):
                    t.id = studio.rig
                    t.bone_target = bone
                # Rotation difference includes rest orientation, so measure
                # relative to a reference aligned with the thigh.
                if bend != "Knee":
                    var.targets[1].bone_target = "SeatRef" + side
                d.expression = "min(1,max(0,(angle-0.3)/1.2))"
