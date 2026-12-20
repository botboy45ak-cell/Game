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
