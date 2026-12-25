# Authoring a reusable Atlas Blender asset

Read the brief, [README](README.md), [manifest](blender-asset.json) and [builder](build.py) first. This repo produces a portable Blender collection that several films can append independently.

## Name and publish

- Use `blender-<kind>-<slug>` in lower case. Supported kinds are `scene` (environment), `character`, `props`, `materials`, `animation` and `lighting`. Use `blender-scene-my-house` for a house set. A finished short belongs in the production template.
- Use the topic `blender-asset`. Check the new copy's topics. For private assets grant Atlas Blender Reader Contents read access. Do not store or request credentials.
- Keep `blender-asset.json` and `build.py` at root. Use schema 1, runtime `blender-4.3`, SDK `1.0.0`, a semantic version and a simple output filename ending in `.blend`. Use `assets: {}` because SDK 1 supports standalone leaf libraries only.
- Maintain stable collection names, anchors and controls. Document origin, axis directions, scale, placement, intended use and licences. Increment the major version for breaking changes. Only create Git tags such as `v1.0.0` when authorised.

## Build contract

1. Implement a deterministic builder that runs as `python3 /source/build.py -- /build/<library>.blend` with Blender's bpy module. Honour the output path after `--`. Start with empty factory settings. Read only local files relative to the script. Use metres, Z up, a single placement root and explicit named anchors. Use seeded randomness for any procedural variations.
2. Export every declared name as a self-contained COLLECTION. Pack textures, append dependencies and avoid absolute links. Keep preview cameras and studio lighting out of the library. Do not export unrelated actions. For a character, document rest pose, rig, bone names, animation ownership and supported controls.
3. Keep build and preview separate. Adapt `preview.py` to reopen the generated file, check actual exports, transforms and control names and render a representative image. Prefer a 1280 × 720 JPEG under 1 MB at `art/cover.jpg`. Update the README image and usage example.
4. No install step, network access, symlinks, submodules, Git LFS pointers, secrets or dependency on a film. Commit source and credited inputs. Exclude generated libraries, caches and full renders. Every tracked file, including README and cover, contributes to the source checksum.
5. Run the README checks. The offline CI validator comes from `atlas-blender/authoring`. Before release also build and reopen the library in Blender 4.3, then test appending it to a clean scene. Report any untested step.
6. For a consuming project use the renderer’s `pin.py` after committing. Provide the full commit, version, collection exports and generated `git-source-v1` SHA-256. Never fabricate release IDs or hashes. Keep library code changes separate from consumer pin updates.
