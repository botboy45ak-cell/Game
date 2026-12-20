# Game Design Document: "Kurukshetra: The Bow and the Charioteer" (working title)

Status: DRAFT v1 (planning). Platform: Android phone first. Engine: Godot 4.4.
Story source: the Mahabharata (Bhishma Parva to Shalya Parva) and the Bhagavad Gita, as
retold in public sources. The game is an original retelling; all art and mechanics are original.

## 1. Pitch

You play Arjuna, the Pandava archer, on the eighteen-day war at Kurukshetra. Krishna is
your charioteer and guide. Each day of the war is a chapter. The game follows Arjuna's
doubt, his duty, and his growth into the warrior who wins with the Gandiva bow and
with his own understanding, not with power alone.

## 2. Story (what the game covers)

Background: the Kuru family is divided. The Kauravas (led by Duryodhana) cheat the Pandavas
out of their share of the kingdom through a rigged dice game. The Pandavas accept exile. The
peace attempts fail, and both sides gather armies at Kurukshetra.

Story chapters (each chapter = a day or a key event):

| Ch | Title | Event | Core gameplay | Emotional beat |
|---|---|---|---|---|
| 0 | The Field Between Armies | Arjuna asks Krishna to drive between the lines. He sees his grandsire, teacher, and cousins, and lays down the bow. | Walk and talk, camera control. No combat. | Doubt |
| 1 | The Song of Duty (Gita) | Krishna speaks the Gita. Arjuna rises. | Dialogue choices (3 answers), camera sweeps. Choices change Arjuna's focus stat. | Resolve |
| 2 | Bhishma's Fall (Day 10) | Arjuna shoots from behind Shikhandi, since Bhishma will not fight him. Bhishma falls on a bed of arrows. | Archery duel: aim, draw, release. Wind and timing matter. | Grief and respect |
| 3 | The Sixteen-Year-Old (Day 13) | Abhimanyu enters the chakravyuha and cannot leave. Arjuna hears of it from the field. | Story scene, then a "rescue" mini-run that fails (teaches the cost of injustice). | Anger |
| 4 | Vow Before Sunset (Day 14) | Arjuna vows to kill Jayadratha before sunset. Krishna hides the sun. | Chariot section: the sun is a timer. Shoot at the right moment. | Determination |
| 5 | The Wheel in the Mud (Day 17) | Karna's chariot wheel sinks. Karna asks for time. Krishna reminds Arjuna of the broken rules. | Duel on foot with ranged then melee phases. Choice moment. | Moral weight |
| 6 | The Final Mace (Day 18) | Duryodhana hides in a lake. Bhima fights him with maces. | Two-player-character mace duel (Bhima is an AI ally). | Justice |
| 7 | The Cosmic Form | Krishna reveals his divine form (Vishvarupa). | Cinematic, then a short divine-form run. | Awe |

Slice for the first playable version (milestone M1): chapters 0, 1, and 2 (about 10 minutes).

## 3. Characters (cast)

- **Arjuna** (player): finest archer, doubtful, grows through the war. Power: Gandiva bow;
  unlocks divine arrows (astras) as he earns them through trials (not stat grinding).
- **Krishna** (guide and ally): charioteer and divine teacher. Does not fight in the main
  war (he vowed not to). Helps through guidance cues, the chariot, and the divine form. See
  design/CHARACTER_DESIGN.md for the look.
- **Bhishma** (boss, chapter 2): the grandsire. Honorable, unbeatable until he chooses to fall.
- **Abhimanyu** (chapter 3): Arjuna's young son. A reminder of the cost of the war.
- **Jayadratha, Karna, Duryodhana, Bhima, Yudhishthira** (later chapters).

Characters and designs must follow the reference policy in design/CHARACTER_DESIGN.md.

## 4. Core mechanics

1. **Archery (primary):** hold to draw, aim with the joystick and camera, release at the
   right moment. Accuracy depends on draw time and a wind indicator. Different arrow types
   (astras) change the effect.
2. **Chariot sections:** an on-rails third-person section with steering (left and right)
   and aiming. Krishna's reins are the timer and the pacing tool.
3. **Melee (secondary):** light and heavy sword attacks with a dodge. Simple combos only.
4. **Dharma meter:** each choice, and whether Arjuna fights honorably or breaks a rule,
   changes the dharma meter. It changes the ending text, not the difficulty.
5. **Gita dialogue:** three answers per exchange. Each answer sets Arjuna's focus stat
   (duty, devotion, or knowledge).

## 5. Progression and reward

- No grinding. Progress is story-based. Each chapter unlocks one new arrow or one new move.
- Collectibles: "embers" (kept from the prototype idea) are replaced by Gita verses; finding
  them unlocks reading text and story notes.

## 6. Levels and world

- Kurukshetra plain at dawn, noon, and dusk: the sun position is the story timer.
- Each chapter has one main area (about 400 x 400 units) and a clear path through it.
- Camp, river, and lake areas are reused across chapters to keep the scope manageable.

## 7. Art direction (locked in CHARACTER_DESIGN.md section 10)

- Stylized 3D, warm sunset palette, gold and deep red, divine glow for Gandiva and Krishna.
- Cinematic camera moves at story beats; a fixed camera during archery.
- Performance target: 30 fps on mid-range Android, 60 fps on high-end.

## 8. Audio

- Music: original, with classical Indian instruments (sitar, bansuri, tabla) as the main
  palette. Final music must be original or licensed for commercial use.
- Sound: bowstring, arrow, shield impacts, and conch calls (Devadatta and Panchajanya).

## 9. UI

- Minimal HUD: health, arrow type, and a sun timer when relevant.
- Touch controls: the same joystick and buttons as the prototype, plus a draw-and-release
  button for archery.

## 10. Technical plan

- Godot 4.4 project (existing), Android APK via GitHub Actions (existing).
- Scenes per chapter, plus a shared player, camera, and HUD.
- Character assets: base model (CC0) plus costume, per design/CHARACTER_DESIGN.md.
- Expressions: add shape keys in the cloud build (Blender bpy) in a later milestone.

## 11. Milestones

| Milestone | Scope | Done when |
|---|---|---|
| M0 (done) | Prototype, character base model, preview | APK builds |
| M1 | Chapters 0-2: Arjuna costume, the bow, Gita dialogue, Bhishma archery duel | You can play the slice on your phone |
| M2 | Chapters 3-4 (Abhimanyu, Jayadratha chariot section) | Chariot and timer work |
| M3 | Chapters 5-7 (Karna, mace duel, divine form) | Full story playable |
| M4 | Polish: audio, expressions, optimization, store page | Release |

## 12. Scope and honesty

- The full 18-day war is more than one person can build quickly. This plan is the full
  story; M1 is the realistic first target.
- Each milestone is shipped as an APK and tested on the phone before the next starts.

## 13. Sources (story)

- Kurukshetra war day-by-day summaries (Free Press Journal, World Hindulogy, Eternal Raga,
  Mahabharat.com, Bharat Devotion, Mahabharata Explorer, Gods and Monsters, Sacred Texts).
- Bhagavad Gita and Mahabharata overview (VedicVani).
