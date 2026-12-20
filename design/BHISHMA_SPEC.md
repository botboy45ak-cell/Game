# Bhishma: character spec for the Blender build (v1)

Bhishma is the boss of chapter 2. He is the grandsire: the oldest warrior on the
field, the man who taught Arjuna, and the one the player must bring down. He should
read as calm and heavy, never as a monster.

Follow the same rules as Arjuna and Krishna: original art, CC0 base kit, the same
65-bone humanoid armature, pose baked into the rest pose, glTF export.

## What the player sees

- Tall and broad: 1.98 units to the top of the head, a little taller and heavier
  than Arjuna, with the weight in the shoulders and chest.
- Age in the face and hair, not in the body: straight back, steady stance, no hunch.
- White hair to the shoulders and a short white beard, both tidy.
- A plain silver circlet, no tall crown: he is a prince, not a king.

## Armour and cloth

- Silver-white plate over the chest and shoulders, dull finish (roughness 0.45),
  with thin gold trim on the edges. Not mirror-bright.
- Arm guards and greaves in the same silver, knee-high boots in dark brown leather.
- White dhoti to mid-calf with a gold hem, a pale sash across the chest, and a
  quiver strap over one shoulder.
- A white battle banner colour is for his army, not for him: no cloth on his back.

## Weapons

- A longbow in the left hand, dark wood with silver tips, unstrung at rest so the
  model reads cleanly in every view.
- A full quiver on the right hip, white fletching.
- No shield: he is an archer and never hides.

## Palette

| Part | Colour |
|---|---|
| Plate | silver-white, 0.78 0.79 0.80 |
| Trim | gold, 0.86 0.66 0.29 |
| Cloth | white, 0.90 0.88 0.84 |
| Sash and hem | pale gold, 0.80 0.70 0.48 |
| Boots and straps | dark brown, 0.24 0.16 0.11 |
| Skin | weathered tan, 0.62 0.47 0.36 |
| Hair and beard | white, 0.92 0.91 0.88 |

## Build files

- `blender/build_bhishma.py` plus modules, in the same shape as
  `build_arjuna.py` and `build_krishna.py`.
- `.github/workflows/design-bhishma.yml`: same bpy install and CC0 zip check,
  renders front, three-quarter, side, back and face, writes
  `design/renders/bhishma-build-log.txt` and commits its output back.
- Export to `assets/characters/bhishma_v1.glb`.
- Preview script `scripts/bhishma_preview.gd`, same layout as the Krishna preview.

## Checks before it counts as done

1. Height check inside the build log, 1.92 to 2.04 units.
2. Five renders looked at, one at a time, against this spec.
3. No body pokes through plate or dhoti in any view.
4. The file loads in Godot and stands in a scene beside Arjuna at the same scale.

## Notes

- The Godot side will place him in chapter 2 with
  `Characters.stand(self, "res://assets/characters/bhishma_v1.glb", 1.98, spot, rot)`.
- Chapter 2 currently uses a straw dummy as a stand-in. When this model lands, the
  dummy is replaced and the four-hit fall becomes his fall.
