# Kurukshetra: The Bow and the Charioteer: status

Last updated 2026-12-21 07:45 IST. Branch `arena/83d40965-game`.

## What a player can do today

1. The game opens on the title screen: "KURUKSHETRA" over the chariot at dawn, Arjuna
   at the wheel and Krishna at the reins. A tap starts the story.
2. Chapter 0, "The Field Between Armies": nine camera beats with their line on screen,
   tap or wait to move on. The plain, two armies, banners, war camp and chariot are all
   real geometry.
3. Chapter 1, "The Song of Duty": three exchanges between Krishna and Arjuna. Each has
   three answers, and every answer moves one focus stat: duty, devotion or knowledge.
   The camera cuts to whoever speaks.
4. Chapter 2, "Bhishma's Fall": drag to aim, hold to draw, release to shoot. Wind pushes
   a weak pull wide. Four clean hits and Bhishma goes down with a line.
5. The end card closes the slice and a tap goes back to the title.

A pause card in the top left corner has Resume and Start again.

## What is real, and what is a stand-in

| Piece | State |
|---|---|
| Arjuna | Real model, v9 build in `arjuna_v8.glb`, no animation yet |
| Krishna | Real model, `krishna_v1.glb`, no animation yet |
| Bhishma | Real model, `bhishma_v1.glb`, close-up defects still to fix |
| Chariot, horses, banner, tent, lake | Built in code, no textures yet |
| Arjuna's bow and hands | Not built, the aim reticle carries the shot |
| Sound | None yet |

## Known gaps

- No animation clips: everybody stands in a baked rest pose.
- Bhishma close up: bare skin band at the waist, bare toes, floating bow and quiver,
  thin beard, fat hair tubes at the temples.
- Chapter 1: Arjuna's cut is an over-the-shoulder shot; his face never fills the frame.
- No sound, no save, no chapter select, no chapter 3 or later.

## Next steps, in order

1. Fix the Bhishma defects in the Blender build.
2. Idle and reins poses for Krishna, draw and release for Arjuna.
3. A first-person bow and hands for chapter 2.
4. Chapter 3 beat sheet, then its scene.

## Where things live

- `scenes/`: `title.tscn`, `story.tscn` (the chapter runner), `chapter0.tscn`,
  `chapter1.tscn`, `chapter2.tscn`, `kurukshetra.tscn`, `sarovar.tscn`.
- `scripts/`: chapter scripts extend `scripts/kurukshetra.gd`; the world is built by
  `scripts/world/*.gd`; `scripts/world/characters.gd` puts a model in a scene at a set
  height.
- `blender/`: one build script per character, run by its workflow.
- `.github/workflows/`: `android-apk.yml` builds the APK and preview frames,
  `design-*.yml` builds characters, `scene-check.yml` renders any scene,
  `world-check.yml` renders the world shots.
- `design/`: specs, renders and the review frames the workflows commit back.
