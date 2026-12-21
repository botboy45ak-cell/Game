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

## Krishna model base and hair cap (assets/characters/krishna_v1.glb)

- Asset: Quaternius **Universal Base Characters** kit, Standard (free) edition.
- Author: Quaternius (https://quaternius.com).
- License: **CC0 1.0 Universal** (public domain dedication). No attribution is required;
  it is given here as a courtesy. The license text ships in the kit as `License_Standard.txt`.
- Files used:
  - `Superhero_Male_FullBody.gltf` (base body mesh, humanoid armature, skin and eye textures).
    The Standard kit has no `Regular_Male` body; `Superhero_Male` is the only male body it
    ships (the same mesh Arjuna uses), slimmed further toward Krishna's lean build.
  - `Hairstyles/.../Hair_SimpleParted.gltf` (hair cap under the crown).
- Download used by CI: `Universal-Base-Characters-Standard.zip` from the GitHub release
  `packs-2` of `WaviestSun/atelier-packs` (checksum-pinned in
  `.github/workflows/design-krishna.yml`, same file and SHA-256 as the Arjuna workflow).
  That mirror repository is MIT-licensed; the models inside are the Quaternius CC0 assets.
- Changes made by this project (see `blender/build_krishna.py` and the Krishna modules it
  imports): the body mesh is slimmed, the arms are posed and the pose is baked into the rest
  pose, the jaw is softened and a gentle smile is modelled into the face mesh, the skin map
  is recoloured to deep blue and the eye map is recoloured (cool sclera, dark brown iris,
  blue lids), the kit textures are resized to 1024 px JPEG inside the GLB (eye maps stay
  256 px PNG), and the crown, peacock feathers, garland, dhoti, angavastram, belt, flute,
  jewelry, tilak, soft brows, wavy hair locks and sandals are built procedurally from
  scratch.

## Bhishma model base, hair and beard (assets/characters/bhishma_v1.glb)

- Asset: Quaternius **Universal Base Characters** kit, Standard (free) edition.
- Author: Quaternius (https://quaternius.com).
- License: **CC0 1.0 Universal** (public domain dedication). No attribution is required;
  it is given here as a courtesy. The license text ships in the kit as `License_Standard.txt`.
- Files used:
  - `Superhero_Male_FullBody.gltf` (base body mesh, humanoid armature, skin and eye textures).
    The Standard kit has no `Regular_Male` body; `Superhero_Male` is the only male body it
    ships (the same mesh Arjuna and Krishna use).
  - `Hairstyles/.../Hair_SimpleParted.gltf` (hair cap).
  - `Hairstyles/.../Hair_Beard.gltf` (beard and moustache).
  - `Hairstyles/.../Eyebrows_Regular.gltf` (eyebrows).
- Download used by CI: `Universal-Base-Characters-Standard.zip` from the GitHub release
  `packs-2` of `WaviestSun/atelier-packs` (checksum-pinned in
  `.github/workflows/design-bhishma.yml`, same file and SHA-256 as the Arjuna and Krishna
  workflows). That mirror repository is MIT-licensed; the models inside are the Quaternius
  CC0 assets.
- Changes made by this project (see `blender/build_bhishma.py` and the Bhishma modules it
  imports): the body mesh is broadened at the shoulders, chest, neck and legs, the arms are
  posed and the pose is baked into the rest pose, the face is aged (hollow cheeks, heavier
  jaw, softer brow ridge), the skin map is recoloured to weathered tan, the hair cap is
  reshaped at the hairline and the nape, the beard is shortened and lifted off the skin, and
  the kit textures are resized to 1024 px JPEG inside the GLB. All plate, cloth, straps,
  boots, quiver, bow, circlet and the extra hair locks are built procedurally from scratch.

## Legacy base body (assets/characters/base_human_knight.glb, not used by the preview scene)

- Asset: Quaternius "Knight" character from the Single Knight Pack.
- Author: Quaternius (https://quaternius.com).
- License: **CC0 1.0 Universal**.
- Obtained from: `github.com/trebeljahr/quaternius-showcase` (repository MIT-licensed,
  models CC0).

## Engine and tools (not redistributed in this repository)

- Godot Engine 4.4 (MIT), Blender / bpy 5.0.1 (GPL, used as a build tool only).
