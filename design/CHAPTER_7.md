# Chapter 7: The Night of the Vow

## Where it sits
Chapter 7 comes after chapter 6, the boy in the circle. Abhimanyu is dead. The
sun is down. Arjuna comes back to a field that has gone quiet, and finds what is
left of his son.

## What the player does
The night is dark and the pyre is the only light. Arjuna swears he will kill
Jayadratha before the next sunset, or walk into the fire himself. The player
keeps that vow alive.

- Five embers rise from the pyre one by one, spreading out into the dark.
- One arrow per ember. A clean hit keeps the vow burning; a miss lets an ember
  die and takes a life off the vow.
- The vow has five lives. Lose all five and the oath breaks; the chapter still
  ends, so the story keeps moving.

## Beats (seconds)
| t | Beat |
|---|---|
| 0.0 | Title card over the dark field |
| 4.0 | Krishna: "He was sixteen." |
| 12.0 | First ember rises |
| 20.0 | Arjuna: "I will find him before the sun sets." |
| 34.0 | Fifth ember rises; the fire drops low |
| 46.0 | Krishna: "Then keep your word. The sun is watching." |
| 56.0 | Close card: the vow holds, or the vow breaks |

## Look
- Night sky, deep blue to black, one line of red on the horizon.
- The pyre in the middle distance (0, 0, -14), flame built from the same burst
  sparks used in chapter 2, tinted orange.
- Arjuna kneels at (0.0, 0.0, -8.6) facing the pyre, hero model, no Aim clip.
- Krishna stands just behind and left of him (1.1, 0.0, -7.4).
- Camera low at (0.55, 1.35, -3.4), looking at the pyre, with a slow push in
  through the chapter and a rise at the close.
- Embers are small glowing spheres that drift up and out, unshaded, so they
  read at a distance.

## Rules
- EYE (0.55, 1.35, -3.4), FIRE (0, 0, -14), VOW_LIVES 5, EMBER_COUNT 5,
  EMBER_FIRST 12.0, EMBER_GAP 5.5, EMBER_FLIGHT 2.6, HIT_RADIUS 0.9,
  CHAPTER_SECONDS 56.
- The script is `scripts/chapter7_vow.gd`, the scene `scenes/chapter7.tscn`,
  with the dialogue in a small overlay `scripts/chapter7_lines.gd`, the same
  way chapter 5 and chapter 6 are built.
- The runner takes it as chapter 7 and the closing card moves to eight.
- Check script `tools/chapter7_check.gd` prints PASS for the timings, the ember
  count against the chapter length, and the hit radius against the ember path.

## Still to do
- Build the scene and the check, then the frames.
- Wire it into `scripts/chapter_runner.gd` and dispatch story and APK builds.
