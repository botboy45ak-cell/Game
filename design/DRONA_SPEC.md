# Drona: character spec for the Blender build (v1)

Drona is the boss of chapter 3, "The Teacher's Wall". He is the teacher of both
Arjuna and Bhishma, the man who arranges the armies into the spiral, and the one who
must not be killed. He reads as old, exact and calm. He never looks angry.

Follow the same rules as Arjuna, Krishna and Bhishma: original art, CC0 base kit, the
same 65-bone humanoid armature, pose baked into the rest pose, glTF export.

## What the player sees

- Old but straight: 1.86 units to the top of the head, a little shorter than Bhishma,
  narrow through the shoulders, back straight, no hunch.
- Age in the face, hands and hair, not in the posture. Thin arms with visible tendon
  lines in the hands.
- Grey hair, pulled back and tied at the neck, a short grey beard, both tidy.
- A thin white thread across the chest and left shoulder, the mark of a teacher.

## Armour and cloth

- He wears almost no armour: a plain bronze chest guard over the heart only, dull
  finish (roughness 0.5), no gold trim, no shoulder plate.
- White dhoti to the ankle with a plain hem, a cream shawl over the left shoulder and
  back, one end falling loose.
- Bare forearms and bare feet in simple dark sandals. No boots: he walks, he does not
  ride into the line.
- No banner, no cape, nothing on his back that flutters.

## Weapons

- A bow in the left hand, pale wood, shorter and thinner than Bhishma's, unstrung at
  rest.
- A tall wooden staff, carried in the right hand, head height, plain.
- A small quiver low on the right hip, brown fletching.
- No shield.

## Palette

| Part | Colour |
|---|---|
| Chest guard | dull bronze, 0.60 0.45 0.26 |
| Cloth | white, 0.91 0.89 0.85 |
| Shawl and hem | cream, 0.84 0.79 0.68 |
| Thread | white, 0.95 0.95 0.92 |
| Staff and bow | pale wood, 0.72 0.60 0.43 |
| Sandals and straps | dark brown, 0.22 0.15 0.10 |
| Skin | warm tan, 0.64 0.50 0.39 |
| Hair and beard | grey, 0.72 0.71 0.69 |

## Build files

- `blender/build_drona.py` plus modules, in the same shape as `build_bhishma.py`.
- `.github/workflows/design-drona.yml`: same bpy install and CC0 zip check, renders
  front, three-quarter, side, back and face, writes
  `design/renders/drona-build-log.txt` and commits its output back.
- Export to `assets/characters/drona_v1.glb`.
- Preview script `scripts/drona_preview.gd`, same layout as the Bhishma preview.

## Checks before it counts as done

1. Height check inside the build log, 1.80 to 1.92 units.
2. Five renders looked at, one at a time, against this spec.
3. Hands and feet read as old, with no gaps at the wrist or ankle.
4. The staff and the bow do not clip the shawl in any view.
5. The file loads in Godot and stands beside Arjuna and Bhishma at the same scale.

## Notes

- Fix the six defects found in Bhishma's first pass before repeating his build shape:
  no bare skin band at the waist, a closed back plate, boots or sandals over the toes,
  a solid beard, thin hair strands at the temples, and weapons held in the hands.
- The Godot side will place him at the centre of the spiral with
  `Characters.stand(self, "res://assets/characters/drona_v1.glb", 1.86, spot, rot)`.
- Chapter 3 has no stand-in yet; until this model lands, the scene waits for it.
