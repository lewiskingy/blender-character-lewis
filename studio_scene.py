"""Build an independent, camera-ready portrait session from the clean rig."""

import bpy, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from photo import setup, view


def studio_scene(source, dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(source.resolve()), link=False) as (library, local):
        assert library.collections == ["Lewis"]
        assert not library.cameras and not library.lights and not library.actions
        local.collections = ["Lewis"]
    scene = bpy.context.scene
    scene.name = "Lewis • daylight"
    scene.collection.children.link(local.collections[0])
    cam = setup(scene)
    view(scene, -16, "portrait", 0.28, 0.0, 0.06, False)
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 1250
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 48
    scene.render.filepath = "//Lewis-portrait.jpg"
    rig = bpy.data.objects["Lewis Rig"]
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                v = area.spaces.active
                v.overlay.show_overlays = False
                v.shading.color_type = "MATERIAL"
                v.region_3d.view_perspective = "CAMERA"
                v.region_3d.view_camera_zoom = 9
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()), compress=True)


if __name__ == "__main__":
    studio_scene(*map(Path, sys.argv[sys.argv.index("--") + 1 :]))
