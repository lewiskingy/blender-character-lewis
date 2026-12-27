# Lewis · Blender character asset

This repository is the starting point for a stylised 3D likeness of Lewis. The current builder, manifest and cover still describe the Northlight starter.

For likeness, proportions, materials and expression tests, see the [visual style and look development](AGENTS.md#look-development-for-reusable-assets) in AGENTS.md and its [reference studies and texture sources](AGENTS.md#resources-for-asset-authors).

## Current example · Northlight

![Northlight, a red and white coastal beacon](art/cover.jpg)

A reusable 16-metre lighthouse modelled in Python. The collection includes the tower, brass lens, windows, gallery and stairs. Its lens has an emissive material. A sweeping beam, environment and camera belong to the film.

## Moving from the example to Lewis

Replace the example builder, manifest, preview and cover together. Set the kind to `character` and document the finished collection, rig and controls. Until then, the following contract and build commands apply to Northlight.

| Contract | Value |
| --- | --- |
| Library | `northlight.blend` |
| Collection | `Northlight` |
| Placement | `Foot` at the base centre, local −Y entrance, +Z up |
| Attachment | `LensAnchor` at local (0, 0, 13.35) m |
| Release | 1.0.0, no dependencies or animation |

## Validate and build

Run the static checks with Python 3.12. For a trusted checkout use Blender 4.3 to build the library, reopen it in a clean scene and regenerate its preview.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python -I tools/validate.py
mkdir -p output
blender -b --factory-startup --python-exit-code 1 -P build.py -- output/northlight.blend
blender -b --factory-startup --python-exit-code 1 -P preview.py -- output/northlight.blend art/cover.jpg
```

## Test the current example in a film

After committing the asset, run this in the asset checkout with the [renderer](https://github.com/lewiskingy/blender-renderer) beside it. Use these example values only while the repository exports Northlight. Regenerate the pin and update the export names when the character is ready.

```bash
python3 ../blender-renderer/pin.py lewiskingy/blender-character-lewis . "$(git rev-parse HEAD)"
```

Put the printed pin under `assets.beacon` in the film’s `blender.lock.json`. Add the following entry to the film’s `blender-project.json` inside `assets`, using the same slug.

```json
{"beacon": {"repository": "lewiskingy/blender-character-lewis", "version": "1.0.0", "exports": ["Northlight"]}}
```

In the film’s `build(ctx)`, append the collection and position its root. Review the library’s exact code before rendering.

```python
tower = ctx.assets.append("beacon", "Northlight")
tower.objects["Foot"].location = (4, 2, 0)
```

The [asset template](https://github.com/lewiskingy/blender-asset-template) contains the original example. The [project template](https://github.com/lewiskingy/blender-project-template) shows the film side of the workflow.
