# Authoring a reusable Atlas Blender asset

Read the brief, [README](README.md), [manifest](blender-asset.json) and [builder](build.py) first. This repo produces a portable Blender collection that several films can append independently.

## Lewis continuity

This repository still builds the Northlight example. Keep the manifest, builder, preview, README and cover consistent as the character replaces it. Use `character` for the finished asset kind. Document the actual collection name, placement root, scale, rest pose, expression controls and supported motions before publishing. Keep individual shot performances in the film.

For a stylised 3D likeness, start with approved reference views. Check the silhouette, hairline and spacing of the eyes, nose and jaw from the front, profile and three-quarter view before exaggerating proportions. Compare neutral and smiling poses. Check eyelid closure and clothing folds under soft frontal and side lighting. Keep private reference photos outside the published library unless explicitly cleared.

## Name and publish

- Use `blender-<kind>-<slug>` in lower case. Supported kinds are `scene` (environment), `character`, `props`, `materials`, `animation` and `lighting`. Use `blender-scene-my-house` for a house set. A finished short belongs in the production template.
- Use the topic `blender-asset`. Check the new copy's topics. For private assets grant Atlas Blender Reader Contents read access. Do not store or request credentials.
- Keep `blender-asset.json` and `build.py` at root. Use schema 1, runtime `blender-4.3`, SDK `1.0.0`, a semantic version and a simple output filename ending in `.blend`. Use `assets: {}` because SDK 1 supports standalone leaf libraries only.
- Maintain stable collection names, anchors and controls. Document origin, axis directions, scale, placement, intended use and licences. Increment the major version for breaking changes. Only create Git tags such as `v1.0.0` when authorised.

## Finding and using external assets

Actively find, download and adapt suitable models, scans, PBR materials and HDRIs during authoring. Check our existing Atlas libraries first. Before spending substantial time building a feature from scratch, search relevant online collections when access permits. Use the best fit as a starting mesh, a finished prop, a source of parts or a surface treatment. The sources below are starting points. Other reputable collections with equally clear rights are welcome.

For Lewis, consider a reusable base mesh, clothing, fabric scans and hair materials. Fit them to the approved reference views and test facial expressions before accepting the topology. Keep private likeness references out of third-party searches and uploads unless explicitly authorised.

### Where to look

| Source | Useful for | What to check |
| --- | --- | --- |
| [Poly Haven](https://polyhaven.com/) | HDRIs, scanned surfaces, realistic models and props | Its assets are CC0. Follow the separate [API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md) when using its service. |
| [ambientCG](https://ambientcg.com/) | PBR material sets, terrain, decals and surface variation | Check the [licence](https://docs.ambientcg.com/license/) and the physical scale of each scan. |
| [Blendkit](https://www.blendkit.com/) | Blender-native furniture, clothing, props and materials | Select CC0 items. Check the [individual licence](https://www.blendkit.com/docs/licenses/) and the rights to included textures. |
| [Sketchfab](https://sketchfab.com/) | Scanned objects, architecture, specialist props and anatomy references | Choose downloadable models with a verified CC0 or public-domain designation. Check the creator and any third-party components. |
| [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets) | Models and examples of glass, metal, fabric and other PBR materials | Read the individual model README and credits. Licences vary. |
| [Kenney](https://kenney.nl/assets) | Stylised props, modular sets and blocking meshes | Verify the pack licence and suitability for the intended shot. |

### Choosing and adapting a resource

1. **Choose for the shot.** Compare suitable candidates with an original build. Consider silhouette, design, camera distance, scale, topology, UVs, deformation, texture fidelity, memory and render time. Use original modelling when it gives a better result. For a signature character, preserve the approved likeness and performance.
2. **Check rights before importing.** Verified CC0 and public-domain assets are approved by default. A free download, a royalty-free label or an open-source add-on licence alone does not establish permission to redistribute the model. Check the mesh and bundled materials, textures and other components. For other licences, confirm project approval and permission for the intended commercial use, adaptation and sharing of editable source files. Meet all attribution and notice obligations. Skip unclear items and continue with an alternative.
3. **Use permitted access.** Use official downloads, authorised APIs or traceable mirrors. Respect service terms, rate limits and account restrictions. Do not buy anything or start a subscription without approval. If access is unavailable, use reviewed local files or create an original substitute. Report significant gaps.
4. **Make it fit.** Inspect files with automatic script execution disabled. Remove unrelated content and external dependencies. Correct units, orientation, normals, pivots and UV scale. Adapt geometry, topology, rigging, wear and shaders to the design. Match the surrounding materials and light. Check the closest intended view and, for moving parts, a short motion test.
5. **Keep the result reproducible.** In the project’s credits or asset register, record title, creator, source URL, licence and evidence link, version or retrieval date, changes, local paths and SHA-256 digests. Retain only the inputs required to rebuild the work. List film inputs in the declared asset manifest. Pack textures. For a standalone library, commit reviewed local inputs and generate the source pin from the reviewed commit when a film adopts it. Keep builders and renders offline and independent of authoring accounts and add-ons.
6. **Report the result.** Name the important resources used, what was adapted and what was built from scratch. Report any limitations on access or testing and flag anything excluded because its rights were unclear.

## Build contract

1. Implement a deterministic builder that runs as `python3 /source/build.py -- /build/<library>.blend` with Blender's bpy module. Honour the output path after `--`. Start with empty factory settings. Read only local files relative to the script. Use metres, Z up, a single placement root and explicit named anchors. Use seeded randomness for any procedural variations.
2. Export every declared name as a self-contained COLLECTION. Pack textures, append dependencies and avoid absolute links. Keep preview cameras and studio lighting out of the library. Do not export unrelated actions. For a character, document rest pose, rig, bone names, animation ownership and supported controls.
3. Keep build and preview separate. Adapt `preview.py` to reopen the generated file, check actual exports, transforms and control names and render a representative image. Prefer a 1280 × 720 JPEG under 1 MB at `art/cover.jpg`. Update the README image and usage example.
4. The builder runs offline with no install step or dependency on a film. Keep symlinks, submodules, Git LFS pointers and secrets out of the repository. Commit source and credited inputs. Exclude generated libraries, caches and full renders. Every tracked file, including README and cover, contributes to the source checksum.
5. Run the README checks. The offline CI validator comes from `atlas-blender/authoring`. Before release also build and reopen the library in Blender 4.3, then test appending it to a clean scene. Report any untested step.
6. For a consuming project use the renderer’s `pin.py` after committing. Provide the full commit, version, collection exports and generated `git-source-v1` SHA-256. Never fabricate release IDs or hashes. Keep library code changes separate from consumer pin updates.

## Look development for reusable assets

Follow the brief’s visual style. When a stylised character shares a realistic set, keep the expressive silhouette and make the weight, construction and surfaces believable. A wing can have an exaggerated shape while its feathers still overlap, fold and catch light like feathers.

1. **Choose a reference view.** Save a baseline of the appended asset at its intended scale. Include a demanding feature such as the eyelids, hairline or a folded collar. Read the silhouette at thumbnail size, then inspect contact points and surface detail at 100%. Check the reverse side and a second camera distance.
2. **Give surfaces distinct physical responses.** Start with Principled BSDF. Use metallic response on exposed brass, coat on enamel, varied roughness on wet boards and sheen on wool. Reserve emission for luminous parts, graphics or a deliberate illustrative effect. Use subtle skin variation, directional hair highlights and fabric sheen to separate the surfaces under different lights.
3. **Match detail to screen size.** Model edges, rims, fasteners and seams where they change the outline or catch highlights. Use a height map through Bump for fine grain. Set the repeat scale in metres and align the grain with the object before adding wear. Use sRGB for base colour and Non-Color for roughness, height and normal maps. Inspect grazing highlights. Move and rotate the placement root to check that textures stay attached.
4. **Relight the preview.** Start with neutral lighting, then try a broad cool sky source and a warm side or back light. Look for a small eye catchlight, readable shadows at contact points and separation from the background. Try AgX for bright highlights. Keep the preview camera, focus, exposure, world and studio lights in `preview.py`. For a lighting asset, export only the named rig and its intended controls.
5. **Test the intended motion.** Exercise the documented controls through their useful range in a clean scene. Check that clothing bends, feather roots follow the skin and attachments stay on their anchors. Try groomed fibres and small surface details first when they convey the movement. Use simulation when visible interaction warrants it. Bake state owned by the asset and verify a backwards seek and fresh reload. Leave shot choreography, weather and contact spray to the film.
6. **Compare like for like.** Render the same pose in fresh processes with matching camera, lens, lighting, frame, device, threads, resolution, sample cap, adaptive threshold, bounces, shutter and denoiser. Report render time separately from library build and load time. For moving assets, check a consecutive clip for sliding textures, flicker and intersections before estimating cost across shots.

### Resources for asset authors

See [Finding and using external assets](#finding-and-using-external-assets) for model libraries, texture sources, licence checks and offline packaging.

- The [Pelican frame 907 study](https://github.com/lewiskingy/blender-short-pelican-brief/tree/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907) shows matched comparisons, physical lighting, wool, feather tracts and goldfish scales. The character studies are posed references. Validate deformation before reusing their geometry in a rig.
- The [nine CC0 maps and checksums](https://github.com/lewiskingy/blender-short-pelican-brief/tree/5a34078e2c02e4228be0adfb578859cab5ff5f86/tools/study907/scans) cover Brown Planks 08 (2K), Caban cloth (1K) and Blue Plaster Weathered (1K). Each set has colour, height and roughness. Start with 1K–2K maps and increase resolution only when the closest view benefits.
- [Highland Lighthouse](https://github.com/lewiskingy/blender-scene-highland-lighthouse) demonstrates a coastal set in metres with placement and lens anchors. Study its exports and controls. Keep this library standalone. A [consuming film](https://github.com/lewiskingy/blender-project-template) can pin and append each reviewed collection independently.
- The [Atlas Blender renderer](https://github.com/lewiskingy/blender-renderer) supports Cycles, denoising, motion blur at supported widths, frame lists, clip ranges and recovery. Use a test film to check the appended asset under the pinned worker settings, which can override scene defaults.
