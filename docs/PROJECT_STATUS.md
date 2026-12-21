# Kurukshetra: The Bow and the Charioteer: status

Last updated 2026-12-21 10:10 IST. Branch `arena/83d40965-game`.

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
5. Chapter 3, "The Teacher's Wall": Drona's army is drawn into a spiral of 124 soldiers
   with one gap between two red banners. The players stands as Arjuna 20 m out. Riders
   come out of the gap one at a time, every 2.4 s, and are in the open for 2 s. Drag to
   swing the aim cone, hold to draw, release to shoot. A shot inside the opening stops
   the oldest rider and lays him down. Six stops and the gap holds, three riders through
   and it is lost. The opening also walks around the coil at 9 degrees a second, so the
   player has to follow it.
6. The end card closes the chapters with the path the player chose, and a tap goes back
   to the title.

A pause card in the top left corner has Resume and Start again.

## What is real, and what is a stand-in

| Piece | State |
|---|---|
| Arjuna | Real model, v9 build in `arjuna_v8.glb`, no animation yet |
| Krishna | Real model, `krishna_v1.glb`, no animation yet |
| Bhishma | Real model, `bhishma_v1.glb`, close-up defects still to fix |
| Drona | Not built. `design/DRONA_SPEC.md` is written; chapter 3 has no Drona in the coil yet |
| Coil soldiers, riders | CC0 base soldier in the army colour, no rider on a horse |
| Chariot, horses, banner, tent, lake | Built in code, no textures yet |
| Arjuna's bow and hands | Not built, the aim cone and HUD carry the shot |
| Sound | None yet |

## Known gaps

- No animation clips: everybody stands in a baked rest pose.
- Bhishma close up: bare skin band at the waist, bare toes, floating bow and quiver,
  thin beard, fat hair tubes at the temples.
- Chapter 1: Arjuna's cut is an over-the-shoulder shot; his face never fills the frame.
- Chapter 3: riders walk, they do not ride. Drona is missing from the middle of the coil.
  The chapter's own end card takes the tap before the runner's path card is seen.
- No sound, no save, no chapter select.

## Next steps, in order

1. Fix the Bhishma defects in the Blender build.
2. Idle and reins poses for Krishna, draw and release for Arjuna.
3. A first-person bow and hands, used by chapters 2 and 3.
4. Build Drona from `design/DRONA_SPEC.md` and stand him in the middle of the coil.
5. Give the riders a horse and a fall, and let the runner's end card win the last tap.

## Where things live

- `scenes/`: `title.tscn`, `story.tscn` (the chapter runner), `chapter0.tscn`,
  `chapter1.tscn`, `chapter2.tscn`, `chapter3.tscn`, `kurukshetra.tscn`,
  `sarovar.tscn`, `spiral_preview.tscn`.
- `scripts/`: chapter scripts extend `scripts/kurukshetra.gd`; the world is built by
  `scripts/world/*.gd`; `scripts/world/characters.gd` puts a model in a scene at a set
  height; `scripts/world/gap_watch.gd` holds the chapter 3 gap and rider rules.
- `tools/`: headless checks that run without a screen: `spiral_check.gd` and
  `gap_watch_check.gd` (run `godot --headless --path . --script tools/<name>.gd`).
- `blender/`: one build script per character, run by its workflow.
- `.github/workflows/`: `android-apk.yml` builds the APK and preview frames,
  `design-*.yml` builds characters, `scene-check.yml` renders any scene,
  `world-check.yml` renders the world shots.
- `design/`: specs, renders and the review frames the workflows commit back.
