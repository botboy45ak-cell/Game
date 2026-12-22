# Chapter 8: The Last Sunset

## Where it sits
Chapter 8 is the last planned chapter. It comes after chapter 7, the night of the
vow. The war is over. The sun is going down on the field one last time.

## What the player does
Arjuna stands in his chariot with one arrow left on the string. Krishna is at the
reins. The player holds the draw and decides what the last arrow is for.

- Hold to draw. The draw fills over about two seconds and then holds.
- The sun drops while the draw is held. When the sun is gone the chapter closes
  on its own, so the player can never be stuck.
- Two ways to let go:
  - Release the draw: the last arrow goes into the ground. The war ends with the
    bow still in his hand.
  - Tap the lower third of the screen while holding: the bow is lowered and the
    arrow is put back. The war ends with no shot fired.
- Either way the chapter ends on its own card, and the runner shows the closing
  card with the path totals.

## Beats (seconds)
| t | Beat |
|---|---|
| 0.0 | Title card over the low sun |
| 3.0 | Krishna: "It is over. Put it down." |
| 10.0 | Arjuna: "One arrow is left." |
| 18.0 | Krishna: "Then choose what it is for." |
| 30.0 | The sun touches the hills |
| 40.0 | Close card: the arrow is loosed, or the bow is lowered |

## Look
- Late sunset: the same daylight script at 0.90, warm red horizon, long shadows.
- The chariot at (0.0, 0.0, -10.0) facing the camera, Arjuna standing in it with
  the hero model and the Aim clip, Krishna at the reins on the left.
- Camera low at (0.9, 1.5, -2.6) looking up at the pair, pushing in slowly and
  rising at the close.
- The last arrow is a single bright shaft on the string, visible in the draw.

## Rules
- EYE (0.9, 1.5, -2.6), CHARIOT (0, 0, -10), CHAPTER_SECONDS 40,
  DRAW_TIME 2.0, SUN_START 0.86, SUN_END 0.99.
- Script `scripts/chapter8_sunset.gd`, scene `scenes/chapter8.tscn`.
- The runner takes it as chapter 8 and the closing card moves to nine.

## Still to do
- Build the scene, render the frames, look at them.
- Wire it into `scripts/chapter_runner.gd` and dispatch story and APK builds.
