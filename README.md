# Lewis · Blender character 3.0

![Lewis seated in a reading corner, lifting a saffron mug with his left hand](art/cover.jpg)

Lewis is a stylised adult character with a 107-bone body and hand rig. His silhouette is based on a height of 5′11″ and an average 90 kg build. His movement is keyframed. The rig has no simulated mass.

- **Animate Lewis** with the standalone `lewis.blend` library. This collection has no keyframes, props, lights or cameras.
- **Watch Tea break** in `Tea-break.blend`. Press Space in the camera view to play the shot. The 10.5-second performance includes an approach, a turn, sitting down, picking up a mug and standing with it. Timeline markers label the beats.
- **Build from source** with the [library commands](#validate-build-and-inspect) and [demo commands](#build-the-demo). Generated libraries, the video and frame sequence stay outside source control.

## Open and pose

Open `lewis.blend` directly, or choose **File → Append → lewis.blend → Collection → Lewis**. Use Material Preview for the wool knit, denim and skin. The saved solid view uses material colours. Select **Lewis Rig** in the Outliner, toggle overlays with **Shift Alt Z** and enter Pose Mode with **Ctrl Tab**. Select bone collections under Armature Data to hide controls you do not need. The green and blue controls distinguish sides. Leave the internal Mechanism collection hidden.

| Library contract | Value |
| --- | --- |
| Version | 3.0.0 · Blender 4.3 |
| Export | `Lewis` · one local collection marked as an asset |
| Coordinates | Metres, +Z up, facing −Y, character left towards +X |
| Placement | `Placement` at ground level between the shoes. Move and rotate this empty for scene placement. |
| Rest | Approximately 1.803 m from sole to crown, feet apart, arms down, hands relaxed, eyes open |
| Head anchors | `EyeLine` at (0, −0.150, 1.612) and `Crown` at (0, 0, 1.803) in the rest pose |
| Hand anchors | `Grip.L` and `Grip.R` at (±0.290, −0.062, 0.757), parented to their hand bones |

### Controls

Side names use `.L` and `.R` from Lewis's perspective. Find the animation sliders on **Lewis Rig → Object Properties → Custom Properties**. The library opens with all sliders at zero. The demo uses inverse kinematics (IK) on all four limbs. Use the control bones in Pose Mode and insert location or rotation keys as needed.

| Task | Controls |
| --- | --- |
| Move the entire rig | The `Master` circle carries the pelvis, all limb targets and pole guides together. |
| Balance | Translate or rotate `Hips` independently of the IK targets. Rotate `Spine`, `Chest`, `Neck`, `Head` and each `Clavicle` for weight shifts, breathing and gestures. |
| Pose by joint | At zero IK influence, pose `UpperArm → Forearm → Hand` or `Thigh → Shin → Foot → Toe` using forward kinematics (FK). |
| Plant a foot | Set the `FootIK.L` or `FootIK.R` slider to 1. Move and rotate its matching shoe outline. Move `Knee` to guide the bend. Local X rotation on `Heel` lifts the toes with a negative angle, `Ball` raises the heel with a positive angle, and `Tip` rolls the whole shoe over its toe. |
| Reach | Set `HandIK.L` or `HandIK.R` to 1 and move or rotate the matching wrist sphere. Move the `Elbow` guide behind and outside the arm. The forearm and shirt cuff take part of the wrist twist. |
| Grasp | Each hand has `Thumb`, `Index`, `Middle`, `Ring` and `Little` sliders from −0.25 to 1. Positive values curl the fingers, negative values open them. Rotate each digit's three bones for fine control, e.g. `Thumb.1.L` for opposition and `Index.3.L` for the fingertip. |
| Look | Move the head-relative `Gaze` ring on local X and Z. Iris movement saturates at ±20 cm horizontally and ±14.3 cm vertically on the control. The glints follow the iris. |
| Express | `Smile` lifts the mouth, cheeks and lower lids. `Blink` closes both eyes. `BrowLift` raises both brows. All range from 0 to 1. |

**Try a squat.** Set both foot sliders to 1, lower `Hips` by 18 cm and shift it 12 cm towards +Y. Tilt the chest forward. The feet stay put as the knees bend and the waistband gathers. Keep the targets in reach because stretch is disabled. Match the targets and pole positions to the limb before switching IK during a shot. There is no automatic snap operator.

The version 2 bone names and anchors remain available. The clavicles, parent hierarchy and limb roll axes changed. Retarget older performances in pose space or keep their original version pinned. New placements and actions belong in the consuming film.

### Wardrobe and scope

The Oxford collar, placket and cuffs, moss wool jumper, jeans and shoes are separate named parts. Hip flexion drives the jumper hem, nap and trouser seat. Knee flexion adjusts the denim. The forefoot bends with the roll controls. The body under the clothes is only partially modelled. For an outfit change, reuse the weight functions and inspect the coverage in `tailoring.py`. The folded panels can overlap in deep poses.

This rig supports body acting, hand contacts, eye aim and closed-mouth expressions. It does not include lip sync, individual facial muscle controls, automatic balance, dynamic cloth or general collision solving.

## Build the demo

After building the library below, run the following from the repository root. The demo appends the collection into a clean scene, creates the set, adds the performance and saves a separate file. Everything plays with automatic script execution disabled. These scripts also run with Blender 4.3's Python module by substituting `python3` for the Blender command through `-P`.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P demo/build_demo.py -- output/lewis.blend output/Tea-break.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P demo/check.py -- output/Tea-break.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P demo/render.py -- output/Tea-break.blend art/cover.jpg 182 1280 24
```

The shot has 252 frames at 24 fps. `demo/performance.py` stores the stride schedule, pose curves and hand positions, then keys the targets, body and face on every frame. Edit those curves for a new performance or edit the action in Blender. `demo/room.py` builds the chair, reading lamp, side table, mug and interior. The camera cuts in on frame 133 and returns wide on 187.

| Frames | Action and contact |
| --- | --- |
| 1–94 | Walk, turn and settle. Foot targets pause during support while the shoe rolls through its pivots. |
| 95–132 | Shift the hips back and sit on the upholstered seat. |
| 133–165 | Look at the mug, extend the left arm and close the fingers around the handle. |
| 166–186 | A Child Of constraint on the mug switches to `Hand.L` with an inverse matrix calculated at contact. The forearm lifts the mug. |
| 187–252 | Bring the torso forward, rise with both feet planted and finish upright with the mug level. |

If you move the table, edit the reach and rebuild the handoff together. The mug and camera have their own animation data. Copying just the rig action omits both. The cushion allows a small contact tolerance. The coffee is modelled as a level surface and has no fluid simulation.

### Render the preview video

```bash
mkdir -p output/frames
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P demo/render.py -- output/Tea-break.blend output/frames 1:253 768 3
ffmpeg -framerate 24 -start_number 1 -i output/frames/%04d.png -frames:v 252 \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -crf 15 -preset slow -colorspace bt709 -color_primaries bt709 \
  -color_trc bt709 -movflags +faststart output/Tea-break.mp4
```

The renderer accepts a Python-style frame range with an exclusive end or a comma-separated list of frames, followed by image width and samples. The preview caps subdivision at one level and uses two light bounces. Use a build with OpenImageDenoise for the low sample count. For higher quality, use the saved scene's render settings and increase samples as needed.

`demo/check.py` reopens the scene, checks all frames, then scrubs out of order. It measures target error, support contact, shoe intersections during the turn, seat height, hand clearance, handle contact at pickup, mug stability, camera framing and sudden limb rotations. These are checks for this performance. Check new choreography separately.

## Validate, build and inspect

Use Python 3.12 for the validator and Blender 4.3 for the asset. The builder runs offline with the Blender Python module or with Blender itself. Run from this checkout.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python -I tools/validate.py
sha256sum -c textiles/SHA256SUMS
mkdir -p output
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build.py -- output/lewis.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/studio.jpg
```

With Blender 4.3's `bpy` installed, the corresponding commands are `python3 build.py -- output/lewis.blend` and `python3 preview.py -- output/lewis.blend output/studio.jpg`. The builder starts with an empty file and saves an openable scene. The preview appends into a separate clean scene and checks the collection, scale, anchors, drivers, packing and transforms before rendering. The studio portrait uses two independently posed copies. The repository cover comes from the demo. The render uses Cycles with OpenImageDenoise where available.

Additional preview arguments are the view, percentage resolution and sample count. For example, render a blink and a five-frame gesture check with these commands.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/blink.jpg blink 75 12
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/pose.jpg motion 40 8
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P preview.py -- output/lewis.blend output/seated.jpg seated 72 8
```

Portrait views include `front`, `profile`, `back`, `smile`, `half` and `blink`. Full-length views include `straight`, `side`, `rear` and `body`. Keep generated libraries and study frames in `output/`.

## Film integration

Run the [renderer](https://github.com/lewiskingy/blender-renderer) pin tool after committing and reviewing the exact source.

```bash
python3 ../blender-renderer/pin.py lewiskingy/blender-character-lewis . "$(git rev-parse HEAD)"
```

Place the printed object under `assets.lewis` in the film's `blender.lock.json`. Use this entry in the `assets` object of `blender-project.json`.

```json
{"lewis": {"repository": "lewiskingy/blender-character-lewis", "version": "3.0.0", "exports": ["Lewis"]}}
```

```python
lewis = ctx.assets.append("lewis", "Lewis")
lewis.objects["Placement"].location = (4, 2, 0)
rig = lewis.objects["Lewis Rig"]
rig["Smile"] = 0.65
rig.update_tag()
```

## Credits and rights

The sculpt, groom, rig, wardrobe geometry, knit pattern, shaders, studio, demonstration props, set and keyframed performance are original work for this character. The private reference photos are excluded. No licence for the character or the subject's likeness is granted here.

The packed textile height map is **Caban** by [Poly Haven](https://polyhaven.com/a/caban), [CC0](https://polyhaven.com/license). The [reviewed scan register](https://github.com/lewiskingy/blender-short-pelican-brief/blob/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907/scans/README.md) identifies its upstream mirror. The [1K JPEG](https://github.com/lewiskingy/blender-short-pelican-brief/blob/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907/scans/caban_disp_1k.jpg) is unchanged at that revision. See [SHA256SUMS](textiles/SHA256SUMS) for the local path and digest. The scan supplies secondary surface variation. `cloth.py` generates the main stockinette height map with Blender’s bundled NumPy, packs it as Non-Color data and adds short mesh fibres at rest. Each 32-column by 40-course tile has a target repeat of 226 mm on the body and sleeves and 181–190 mm on ribbing. The repeat count around each panel is rounded to avoid half stitches at the seam. The jeans have a diagonal twill shader and a wash painted into vertex colours. Both texture inputs are packed in the library.
