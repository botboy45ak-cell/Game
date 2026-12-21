# Character Design: Arjuna and Krishna (Mahabharata)

Status: DESIGN DRAFT for review. No 3D models are built yet.

## 0. Reference policy (copyright-safe)

- Do NOT copy or trace character designs from any modern film, series, or animation
  (including Netflix productions). Those designs are copyrighted.
- Allowed references: public-domain classical Indian art (for example, 19th-century
  paintings by Raja Ravi Varma), and original designs we create ourselves.
- Every costume, color, and silhouette in this document is an original choice for this game.
- Use references only to understand the story and traditional symbols (bow, chariot,
  peacock feather, flute), not to copy any specific look.

## 1. Story context (original game, respectful retelling)

The game follows Arjuna, the Pandava archer, and his charioteer and guide Krishna,
during the great war of Kurukshetra. The story focuses on Arjuna's doubt and growth,
and on Krishna's teaching. Keep the tone serious and reverent, not comic.

Key moments to design around (to be approved):
1. Arjuna on the chariot, doubt before the battle (Krishna's counsel).
2. Arjuna's archery duel and the power of the bow Gandiva.
3. Krishna's divine form revealed (the Vishvarupa moment).

## 2. Arjuna: the Pandava archer

| Item | Design |
|---|---|
| Role | Player character (protagonist) |
| Age / build | Young adult (around 25), athletic, lean and strong, balanced proportions |
| Height (in game units) | 1.85 m |
| Skin and hair | Warm brown skin, dark hair tied up in a topknot, short beard |
| Costume | Light armor over a dark tunic, leather arm guards, a simple crown or circlet |
| Signature weapon | Gandiva bow (large recurve), quiver on back, two swords for close combat |
| Color palette | Deep red, bronze, dark brown leather, gold accents |
| Personality cues | Focused, humble, torn between duty and family; posture is tense when doubtful |

### Arjuna joint list (humanoid rig, Godot / Mixamo naming)
Spine chain: Hips, Spine, Spine1, Spine2, Neck, Head.
Arms: Shoulder_L/R, UpperArm_L/R, Forearm_L/R, Hand_L/R, with finger chains
(Thumb, Index, Middle, Ring, Pinky, each 3 joints).
Legs: UpLeg_L/R, Leg_L/R, Foot_L/R, Toe_L/R.
Extra joints for the bow and cloth: Quiver_root, Cape_01..04 (chain for cloth motion).
Total: about 60 joints (most game rigs use 50–70).

## 3. Krishna: divine charioteer

| Item | Design |
|---|---|
| Role | Companion and guide (AI-controlled ally, with story events) |
| Age / build | Ageless, calm, graceful, slim-to-average build |
| Height (in game units) | 1.82 m |
| Skin and hair | Blue complexion (traditional iconography), dark wavy hair, peacock-feather crown |
| Costume | Yellow silk dhoti, gold armlets and necklaces, flower garland (vaijayanti) |
| Signature item | A flute (bansuri) for calm moments, and reins for the chariot |
| Color palette | Deep blue, saffron yellow, peacock green, gold |
| Personality cues | Serene, playful, wise; in the divine form the body glows and grows larger |

### Krishna joint list
Same humanoid rig as Arjuna so animations can be shared, plus:
Crown_root, Feather_01..03 (small chain for feather sway), Garland_01..04 (cloth/flower chain).
Total: about 60 joints.

## 4. Facial expression set (shared rig, blendshapes)

Each expression is a blend of face joints or blendshapes, from 0 to 1 strength.
Minimum set for story scenes:

| Expression | Used for | Arjuna | Krishna |
|---|---|---|---|
| Neutral | Idle | Yes | Yes |
| Doubt | Before the battle | Brows up in center, mouth tight | Not used |
| Determination | Attacks, aiming | Brows down, jaw set | Not used |
| Grief | Family losses | Eyes narrow, lip trembling | Soft sad eyes |
| Anger | Enemy fights | Brows down hard, teeth clench | Not used |
| Joy / peace | Victory, calm | Slight smile | Gentle smile |
| Serenity | Teaching | Eyes soft, mouth relaxed | Main expression |
| Divine awe | Vishvarupa | Wide eyes, open mouth | Not used |
| Mouth visemes | Speech sync | 8 mouth shapes | 8 mouth shapes |
| Eye blink, look-at | Always | Yes | Yes |

Blendshape count target: about 40 per character (face + eyes + brows), within mobile limits.

## 5. Movement set (animations to create)

Locomotion:
- Idle (breathing, weight shift), walk, run, sprint, strafe left/right, turn in place.
- Jump start, air, land (soft and hard).

Combat (Arjuna):
- Light sword attack (3-hit combo), heavy overhead strike, block, dodge roll, hit reaction, death.
- Bow: draw, hold aim, release, reload idle.

Story / companion (Krishna):
- Flute playing (idle variant), chariot reins holding, teaching pose (hand raised),
  walk beside Arjuna, blessing gesture.

Divine form (Krishna only): slow float, arms widen, glow effect.

## 6. Motion generation with NVIDIA Kimodo (prompts for later)

Kimodo (github.com/nv-tlabs/kimodo) generates motion from text. Use the SOMA skeleton
model (Kimodo-SOMA-RP-v1), export BVH with the standard T-pose unchecked, then retarget
to our rig (Soma-retargeter, per NVIDIA's docs). Status: NOT run yet. Needs an NVIDIA
GPU with about 17 GB VRAM, or <3 GB with the CPU text encoder, plus a Hugging Face token
and access to the gated Llama text model.

Prompts to run (each clip 3–8 seconds):
- "A man stands alert holding a bow, slowly breathing, weight shifting."
- "A man draws a large bow back to his ear, holds, then releases an arrow."
- "A man swings a sword in a three-hit combo, each strike heavier."
- "A man walks forward steadily with a calm, confident stride."
- "A man turns around, looks back over his shoulder in doubt, then stands still."
- "A calm man sits cross-legged and plays a flute, swaying gently."
- "A man raises one hand in a teaching gesture, speaking calmly."

## 7. Build plan (after approval)

1. Approve the designs and concept art (images below).
2. Get a rigged base body (free, licensed, humanoid, about 60 joints) and dress it
   for each character.
3. Add the facial expression blendshapes.
4. Create or retarget the movement set.
5. Put both characters into a test scene, check them on the phone, then iterate.

## 8. Licensing and rules

- Use only assets whose license we have checked (CC0, or licenses that allow commercial use).
- Kimodo model weights have NVIDIA's own license. Check it before shipping any motion.
- Depict the characters respectfully. Keep the religious imagery and the story accurate.

## 9. Divine and cinematic revision (v3)

Source of mythological details: classical Hindu texts and iconography that are in the
public domain (the Mahabharata and Bhagavad Gita stories, and traditional symbols).
All visual choices below are original to this game.

### Mythological elements to use

| Element | Meaning | Use in game |
|---|---|---|
| Gandiva | Divine bow, given to Arjuna by Agni | Glowing golden-blue energy along the limbs; sparks when drawn |
| Devadatta | Arjuna's conch | Blown before battle; sound ripple effect |
| Panchajanya | Krishna's conch | Krishna's signature call; gold wave effect |
| Sudarshana Chakra | Krishna's spinning discus | Optional divine weapon in the divine-form scene |
| Tilaka (forehead mark) | Devotion | Both characters |
| Lotus, sun, and conch motifs | Divinity and purity | Armor engravings and jewelry |
| Vishvarupa | Krishna's cosmic form (Gita, ch. 11): many faces, light like a thousand suns | Final divine-form cinematic |
| Peacock feather | Krishna's crown, a symbol of beauty and grace | Feather glows softly in the divine form |

### Arjuna v3: the devoted warrior
- Cinematic look: rim light in gold, a dusk sky, and cloth and hair blown by a divine wind.
- Armor: lacquered deep-red plates with gold lotus engravings and a sun-disc on the forearm.
- Stance: standing firm, drawing Gandiva, with a faint divine aura around the bow.
- Expression set: determination and divine awe (the Vishvarupa moment).

### Krishna v3: the divine charioteer
- Cinematic look: a cosmic sky with stars behind him, soft golden halo, and a warm rim light.
- Costume: layered saffron silk with gold embroidery, peacock-feather crown with a faint glow.
- Stance: calm and playful, one hand on the reins, flute at the waist.
- Expression set: serenity (teaching), and divine awe (the Vishvarupa moment).

### Divine-form cinematic (Krishna)
- Krishna's body expands with many arms and a radiant light, as in the Gita's Vishvarupa.
- Use a slow camera push-in, with a rising score and bloom glow.
- Only for the key story scene; keep the mobile effect budget in mind.

### Production notes
- Keep the stylized look that Arjuna v2 uses, and apply it to Krishna as well, so the two match.
- The glow and aura effects are shader work, so keep them cheap enough for mid-range phones.

## 10. Approved direction (decision)

- Art style: STYLIZED 3D (the v2 look), for both Arjuna and Krishna.
- Mood and lighting references: the v3 concepts (divine glow, cinematic dusk, cosmic night).
- Reference images: design/arjuna_v2.png, design/krishna_v2.png (look),
  design/arjuna_v3.png, design/krishna_v3.png (mood).
- Build order: (1) rigged stylized base body with the ~60-joint humanoid rig,
  (2) Arjuna costume, (3) Krishna costume, (4) expression blendshapes,
  (5) idle and walk animations, (6) divine effects.

## 11. Base model (sourced)

- Base: Quaternius "Knight" (CC0), humanoid rig, 31 joints, 12 animations.
- Stored at assets/characters/base_human_knight.glb (see assets/characters/SOURCE.md).
- Preview scene: scenes/arjuna_preview.tscn (set as the main scene for now).
- Superseded for the Arjuna character by the Universal Base Characters kit (CC0), slimmed
  and posed in blender/build_arjuna.py. See THIRD_PARTY_NOTICES.md.
- Arjuna v7 (assets/characters/arjuna_v7.glb, renders in design/renders/arjuna_v7_*.png):
  relaxed standing pose baked into the rest pose; armor cut from the body surface with gold
  piping (gorget, layered breastplate, pauldrons, belt, bracers with sun emblem on the left
  arm, leather wraps on the right); dark kilt with red tabard and red tassets; red greaves
  with leather straps; boots; topknot, hair cap, side locks, beard and brows; quiver with
  arrows and the recurve Gandiva bow carried on the back. The preview scene uses this model.
- Arjuna v8 (assets/characters/arjuna_v8.glb, renders in design/renders/arjuna_v8_*.png):
  leaner athletic build (narrow waist and hips, longer legs, thinner arms); steel trim on the
  deep red lacquer plates; scalloped lapped breastplate rows; narrower two-lame pauldrons;
  bare upper arms and bare shins with criss-cross leather straps; simple leather sandals with
  thin soles; short dark cloth kilt ending mid-thigh, skinned to the body so it follows the
  legs, with three lapped rows of red tassets on the front and sides and the pointed tabard;
  red bracer with steel sun emblem on the left arm and leather wraps on the right; deeper
  recurve Gandiva bow at the left side of the back with recurved tips, steel fittings and a
  taut string; dark quiver with dark-fletched arrows over the left shoulder; topknot, hair
  cap, long back hair, two loose strands by the ears, softer brows, beard and a slight smile.
  The GLB is about 2.2 MB (parts merged by material and decimated, kit textures resized to
  1024 px JPEG). The preview scene uses this model.
- Arjuna v9 (assets/characters/arjuna_v9.glb, renders in design/renders/arjuna_v9_*.png):
  flatter, less glossy lacquer (no plastic shine); engraved lotus-petal lines on the breastplate,
  pauldrons and tassets and a small steel sun disc on the chest; flat hanging tassets with
  straight seams, chamfered square-ish lower corners and a slightly uneven lower edge, front
  and sides only, narrower at the sides; the pointed tabard hangs close to the plates; the
  quiver lies more diagonally across the back so the back hair shows; the back hair is three
  wide locks that merge at the topknot root; open-toed sandals with bare toes and a strap over
  the toes; duller steel trim. The GLB is about 2.3 MB. The preview scene uses this model.
- Krishna v1 (assets/characters/krishna_v1.glb, renders in design/renders/krishna_v1_*.png):
  built by `blender/build_krishna.py` (modules `krishna_core.py`, `krishna_kit.py`,
  `krishna_fit.py`, `krishna_parts.py`, `krishna_export.py`; CI workflow
  `.github/workflows/design-krishna.yml`). Base body: the same CC0 Quaternius Universal
  Base Characters Standard kit as Arjuna; the kit has no `Regular_Male`, so the
  `Superhero_Male` body is used and slimmed further toward a lean build. Deep-blue skin
  (the painted skin map recoloured, slightly glossy), calm face with a gentle closed smile,
  lifted cheeks, larger eyes with cool white sclera and dark brown iris, soft arched dark
  brows, thin white tilak with a red dot. Long dark wavy hair (kit cap plus wavy side,
  cheek and back locks falling to the shoulder blades) under a tall gold kirita crown with
  stepped tapering tiers, gold rims, bead row, a front crest with green and red gems and a
  finial, and a fan of six peacock feathers with layered eye spots behind it. Saffron silk
  dhoti with a pleated front panel and gold hem border, saffron angavastram draped over the
  left shoulder and hanging down the back with gold borders, gold waist belt with beads and
  a green-gem medallion, bamboo flute with gold bands and a red tassel tucked at the waist
  sash, white and orange marigold garland with green leaves, gold necklace with green-gem
  pendant, armlets, stacked bracelets, anklets and earrings, and brown sandals with gold
  straps. Pose: right arm forward with a loose grip as if on the reins, left arm relaxed
  beside the hip; the pose is baked into the rest pose. Size: GLB height about 2.04 m to
  the feather tips (body about 1.84 m, same as Arjuna's head height), file about 3.0 MB
  (parts merged by material and decimated, kit textures resized to 1024 px JPEG). Skinned to
  the same 65-bone humanoid armature as Arjuna. Preview script:
  `scripts/krishna_preview.gd`. No animation clips yet; no facial blendshapes yet.
- Bhishma v1 (assets/characters/bhishma_v1.glb, renders in design/renders/bhishma_v1_*.png):
  the chapter 2 boss, built by `blender/build_bhishma.py` (modules `bhishma_core.py`,
  `bhishma_kit.py`, `bhishma_fit.py`, `bhishma_parts.py`, `bhishma_export.py`; CI workflow
  `.github/workflows/design-bhishma.yml`). Base body: the same CC0 Quaternius Universal Base
  Characters Standard kit; the body is broadened at the shoulders and chest, the neck is
  thicker and the legs are heavier, and the whole figure is scaled to 1.98 units tall. The
  pose is baked into the rest pose: left arm down holding the long unstrung bow, right arm
  relaxed, straight back. Weathered tan skin (the painted skin map recoloured), calm level
  mouth, hollow cheeks, heavier jaw, white brows. White hair to the shoulders (kit hair cap
  plus tidy swept-back side and back locks) and a short white beard, under a plain thin
  silver circlet on the brow. Dull silver-white plate with thin gold trim over chest and
  shoulders (gorget, lapped waist band, two-lame pauldrons, bracers, greaves over the shins),
  a brown leather belt, a white dhoti to mid-calf with a pale gold hem, a pale sash across
  the chest, a leather quiver strap over the left shoulder, a full quiver low on the right
  hip with white fletching, a long dark-wood longbow with silver tips and a leather grip in
  the left hand, knee-high dark brown boots. No shield, no cloth on the back. Skinned to the
  same 65-bone humanoid armature as Arjuna and Krishna. Preview script:
  `scripts/bhishma_preview.gd`. No animation clips yet; no facial blendshapes yet.
- Not yet done: animation clips (idle, walk, draw bow), facial expression blendshapes,
  and swapping the preview for the playable scene.
