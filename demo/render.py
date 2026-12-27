"""Render a chosen range from the saved demo with Cycles."""

import sys
from pathlib import Path
import bpy
import _cycles

src, folder, frames, width, samples = sys.argv[sys.argv.index("--") + 1 :]
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()), use_scripts=False)
scene = bpy.context.scene
scene.render.resolution_x = int(width)
scene.render.resolution_y = int(width) * 9 // 16
scene.render.use_persistent_data = True
scene.render.use_simplify = True
scene.render.simplify_subdivision_render = 1
scene.cycles.samples = int(samples)
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = _cycles.with_openimagedenoise
scene.cycles.use_animated_seed = False
scene.cycles.denoising_quality = "BALANCED"
scene.cycles.denoising_prefilter = "FAST"
still = Path(folder).suffix.lower() == ".jpg"
if still and not frames.isdigit():
    raise ValueError("Supply one frame number for a JPEG")
scene.render.image_settings.file_format = "JPEG" if still else "PNG"
scene.render.image_settings.quality = 95
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 15
for f in (
    range(*map(int, frames.split(":")))
    if ":" in frames
    else map(int, frames.split(","))
):
    scene.frame_set(f)
    scene.render.filepath = str(
        Path(folder).resolve() if still else Path(folder).resolve() / f"{f:04d}.png"
    )
    bpy.ops.render.render(write_still=True)
