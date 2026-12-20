# Third-party notices

## Arjuna model base and hair (assets/characters/arjuna_v9.glb; earlier v8 and v7)

- Asset: Quaternius **Universal Base Characters** kit, Standard (free) edition.
- Author: Quaternius (https://quaternius.com).
- License: **CC0 1.0 Universal** (public domain dedication). No attribution is required;
  it is given here as a courtesy. The license text ships in the kit as `License_Standard.txt`.
- Files used:
  - `Superhero_Male_FullBody.gltf` (base body mesh, humanoid armature, skin and eye textures).
  - `Hairstyles/.../Hair_SimpleParted.gltf` (hair cap).
  - `Hairstyles/.../Hair_Beard.gltf` (beard and moustache).
  - `Hairstyles/.../Eyebrows_Regular.gltf` (eyebrows).
- Download used by CI: `Universal-Base-Characters-Standard.zip` from the GitHub release
  `packs-2` of `WaviestSun/atelier-packs` (checksum-pinned in
  `.github/workflows/design-arjuna.yml`). That mirror repository is MIT-licensed; the
  models inside are the Quaternius CC0 assets.
- Changes made by this project (see `blender/build_arjuna.py` and the modules it imports):
  the body mesh is slimmed and the legs are lengthened, the arms are posed and the pose is
  baked into the rest pose, the hair materials are darkened and the brows are slimmed, the
  skin textures are resized to 1024 px JPEG inside the GLB, and all armor, cloth, straps,
  ornaments, sandals, bow, quiver and hair pieces marked `Topknot*`, `BackLock*`,
  `SideLock*`, `LooseStrand*` are built procedurally from scratch.

## Legacy base body (assets/characters/base_human_knight.glb, not used by the preview scene)

- Asset: Quaternius "Knight" character from the Single Knight Pack.
- Author: Quaternius (https://quaternius.com).
- License: **CC0 1.0 Universal**.
- Obtained from: `github.com/trebeljahr/quaternius-showcase` (repository MIT-licensed,
  models CC0).

## Engine and tools (not redistributed in this repository)

- Godot Engine 4.4 (MIT), Blender / bpy 5.0.1 (GPL, used as a build tool only).
