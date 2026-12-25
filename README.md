# Northlight

![Northlight, a red and white coastal beacon](art/cover.jpg)

A reusable 16-metre lighthouse modelled in Python. The collection includes the tower, brass lens, windows, gallery and stairs. Its lens has an emissive material. A sweeping beam, environment and camera belong to the film.

## Create an asset

Use this GitHub template to create a repo such as `blender-props-northlight`. Add the topic `blender-asset`. For a private copy give Atlas Blender Reader read access, then refresh **Assets**. For a new design follow [AGENTS.md](AGENTS.md).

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

## Use in a film

After committing the asset, run this in the asset checkout with the [renderer](https://github.com/lewiskingy/blender-renderer) beside it. Substitute the actual GitHub slug.

```bash
python3 ../blender-renderer/pin.py lewiskingy/blender-props-northlight . "$(git rev-parse HEAD)"
```

Put the printed pin under `assets.beacon` in the film’s `blender.lock.json`. Add the following entry to the film’s `blender-project.json` inside `assets`, using the same slug.

```json
{"beacon": {"repository": "lewiskingy/blender-props-northlight", "version": "1.0.0", "exports": ["Northlight"]}}
```

In the film’s `build(ctx)`, append the collection and position its root. Review the library’s exact code before rendering.

```python
tower = ctx.assets.append("beacon", "Northlight")
tower.objects["Foot"].location = (4, 2, 0)
```

To use the template itself for a test, substitute `lewiskingy/blender-asset-template` in both places. The [project starter](https://github.com/lewiskingy/blender-project-template) is independent of this library.
