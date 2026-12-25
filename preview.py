"""Reopen the exported collection and render its cover in a separate scene."""

import sys
from pathlib import Path
import bpy
from mathutils import Vector

library, cover = sys.argv[sys.argv.index("--") + 1 :]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(Path(library).resolve()), link=False) as (src, dst):
    assert "Northlight" in src.collections
    dst.collections = ["Northlight"]
collection = dst.collections[0]
s.collection.children.link(collection)
assert collection.objects["LensAnchor"].parent == collection.objects["Foot"]
assert all(obj.type in {"MESH", "EMPTY"} for obj in collection.objects)
target = Vector((0, 0, 7.6))


def aim(obj):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


for position, colour, power in [
    ((-9, -11, 21), (1, 0.77, 0.57), 6200),
    ((5, 6, 16), (0.52, 0.85, 1), 5100),
    ((9, -7, 10), (0.5, 0.74, 1), 1450),
]:
    bpy.ops.object.light_add(type="AREA", location=position)
    light = bpy.context.object
    aim(light)
    light.data.energy, light.data.size, light.data.color = power, 9, colour
bpy.ops.mesh.primitive_plane_add(size=1000, location=(0, 0, -0.01))
mat = bpy.data.materials.new("Sea slate")
mat.diffuse_color = (0.024, 0.085, 0.12, 1)
bpy.context.object.data.materials.append(mat)
s.world = bpy.data.worlds.new("Harbour")
s.world.color = (0.22, 0.36, 0.48)
bpy.ops.object.camera_add(location=(16, -29, 18))
s.camera = bpy.context.object
aim(s.camera)
s.camera.data.type = "ORTHO"
s.camera.data.ortho_scale = 33
s.render.engine = "CYCLES"
s.cycles.samples = 20
s.view_settings.look = "AgX - Medium High Contrast"
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 92
s.render.filepath = str(Path(cover).resolve())
bpy.ops.render.render(write_still=True)
