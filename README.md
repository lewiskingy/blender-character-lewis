# Lewis · Blender character

![Lewis in a moss green jumper, claret shirt and indigo jeans, shown in portrait and full length](art/cover.jpg)

Lewis is a stylised adult character for standing shots, portraits and small gestures. His silhouette is based on a height of 5′11″ and an average 90 kg build. Those measurements inform the design. The rig has no simulated mass.

## Open and pose

Open `lewis.blend` directly, or use **File → Append → lewis.blend → Collection → Lewis**. Use Material Preview for the skin tones, iris detail and wool grain. The saved viewport uses solid material colours and hides overlays. Toggle overlays with **Shift Alt Z** or the viewport button to see the skeleton. Enable **In Front** on the armature if you want to see it through the clothes.

| Library contract | Value |
| --- | --- |
| Version | 2.0.0 · replaces the starter collection |
| Export | `Lewis` · one local collection marked as an asset |
| Coordinates | Metres, +Z up, facing −Y, character left towards +X |
| Placement | `Placement` at ground level between the shoes. Move and rotate this empty. |
| Rest | Approximately 1.803 m from sole to crown, feet apart, arms down, hands relaxed, eyes open |
| Head anchors | `EyeLine` at (0, −0.150, 1.612) and `Crown` at (0, 0, 1.803) in the rest pose |
| Hand anchors | `Grip.L` and `Grip.R` at (±0.290, −0.062, 0.757), parented to their hand bones |

Select **Lewis Rig** in the Outliner. In **Object Properties → Custom Properties**, animate these sliders from 0 to 1. The saved values are all zero.

| Property | At 1 |
| --- | --- |
| `Smile` | Closed smile with raised corners, cheeks and matching stubble |
| `Blink` | Both eyelids shut |
| `BrowLift` | Both eyebrows lifted 10 mm |

Use Pose Mode for forward kinematics. The centre chain is `Hips → Spine → Chest → Neck → Head`. The arms use `UpperArm → Forearm → Hand` and the legs use `Thigh → Shin → Foot`. Append `.L` or `.R` to each limb bone. The head carries the gaze. The film owns keyframes, cameras and lights.

Start with a head turn of 20°, an elbow bend of 55° or a small shift of weight. Check the cloth at shoulders and hips for larger movements. The mesh uses overlapping garment panels, skinned folds and rigid shoe parts. There is no IK, finger articulation, separate eye aim, speech rig or cloth simulation.

The outfit consists of a patterned shirt collar, button band and cuffs, a ribbed wool jumper, straight jeans and leather lace-ups. To recolour, edit the shared materials in the Shader Editor. For a replacement garment, reuse the armature modifier and vertex groups on the corresponding panels in `tailoring.py`. Only the visible skin and shirt sections are modelled. A short-sleeved or open-neck outfit may require additional geometry.

## Validate, build and inspect

Use Python 3.12 for the validator and Blender 4.3 for the asset. The builder runs offline with the Blender Python module or with Blender itself. Run from this checkout.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python -I tools/validate.py
sha256sum -c textiles/SHA256SUMS
mkdir -p output
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build.py -- output/lewis.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend art/cover.jpg
```

With Blender 4.3's `bpy` installed, the corresponding commands are `python3 build.py -- output/lewis.blend` and `python3 preview.py -- output/lewis.blend art/cover.jpg`. The builder starts with an empty file and saves an openable scene. The preview appends into a separate clean scene and checks the collection, scale, anchors, drivers, packing and transforms before rendering. The cover uses two independently posed copies. The render uses Cycles with OpenImageDenoise where available.

Additional preview arguments are the view, percentage resolution and sample count. For example, render a blink and a five-frame gesture check with these commands.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/blink.jpg blink 75 12
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/pose.jpg motion 40 8
```

Portrait views include `front`, `profile`, `back`, `smile`, `half` and `blink`. Full-length views include `straight`, `side`, `rear` and `body`. Keep generated libraries and study frames in `output/`.

## Film integration

Run the [renderer](https://github.com/lewiskingy/blender-renderer) pin tool after committing and reviewing the exact source.

```bash
python3 ../blender-renderer/pin.py lewiskingy/blender-character-lewis . "$(git rev-parse HEAD)"
```

Place the printed object under `assets.lewis` in the film's `blender.lock.json`. Use this entry in the `assets` object of `blender-project.json`.

```json
{"lewis": {"repository": "lewiskingy/blender-character-lewis", "version": "2.0.0", "exports": ["Lewis"]}}
```

```python
lewis = ctx.assets.append("lewis", "Lewis")
lewis.objects["Placement"].location = (4, 2, 0)
rig = lewis.objects["Lewis Rig"]
rig["Smile"] = 0.65
rig.update_tag()
```

## Credits and rights

The sculpt, groom, rig, wardrobe geometry, printed sprigs, shaders and studio are original work for this character. The private reference photos are excluded. No licence for the character or the subject's likeness is granted here.

The packed textile height map is **Caban** by [Poly Haven](https://polyhaven.com/a/caban), [CC0](https://polyhaven.com/license). The [reviewed scan register](https://github.com/lewiskingy/blender-short-pelican-brief/blob/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907/scans/README.md) identifies its upstream mirror. The [1K JPEG](https://github.com/lewiskingy/blender-short-pelican-brief/blob/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907/scans/caban_disp_1k.jpg) is unchanged at that revision. See [SHA256SUMS](textiles/SHA256SUMS) for the local path and digest. It drives Non-Color bump at a nominal 312 mm repeat on the jumper, 260–280 mm on the ribbing and 176 mm at reduced strength on the jeans. The fabric colours are authored separately.
