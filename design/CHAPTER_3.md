# Chapter 3: "The Teacher's Wall"

Beat sheet for the fourth chapter of the slice. Follows chapter 2, "Bhishma's Fall".
Same rules as chapters 0-2: everything is built in code plus the three character
models, no cutscenes longer than a beat, and every beat is playable with one thumb.

## What changes for the player

Chapter 2 taught the shot. Chapter 3 asks the player to read a battlefield before
shooting: Drona has drawn the armies into a spiral, and the gap closes if the player
waits. The new idea is **a shot that must be timed**, not just aimed.

## Beats

| # | Scene | What the player does | What it teaches |
|---|---|---|---|
| 1 | Dawn, the army reforming after Bhishma falls | Watch, tap through four lines | The war continues; nobody has won |
| 2 | Drona's spiral seen from above, camera circling down | Nothing, then the first shot | The formation has one gap |
| 3 | At the gap, riders pour through if the player misses | Shoot the lead rider before he clears the gap | Timing beats aiming |
| 4 | Spiral tightens, gap moves with the sun | Aim and shoot three times at a moving gap | Reading movement |
| 5 | Drona himself at the centre, behind his students | Shoot past the students, never at them | Conscience: he is still the teacher |
| 6 | Drona lowers his bow and steps back | One line from him, one from Krishna | The teacher yields, he is not beaten |
| 7 | End card with the path totals | Tap to the next chapter | The path keeps counting |

Lines, in the game's plain English, short enough for a phone:

- Arjuna: "He built this wall to teach me."
- Krishna: "Then read it, and pass it."
- Arjuna: "If I shoot past my teacher, what am I?"
- Krishna: "A student who learned."
- Drona: "You found the gap. I made it for you."

## What it needs built

1. `scenes/chapter3.tscn` and `scripts/chapter3_spiral.gd`, extending
   `scripts/kurukshetra.gd` like the other chapters.
2. A spiral formation in `scripts/world/armies.gd`: a new `spiral()` builder that lays
   soldiers along three turns with a gap that walks around the ring.
3. A Drona model. Same pipeline as Bhishma: `design/DRONA_SPEC.md`,
   `blender/build_drona.py`, `design-drona.yml`. Older man, white dhoti, no armour
   beyond a chest guard, a staff and a bow, grey hair, calm.
4. Reuse the chapter 2 aim, draw and wind code by moving it into
   `scripts/world/shooting.gd`, so chapters 2 and 3 share one block instead of two.

## Checks before it counts as done

- The gap is where the camera shows it, and a miss really lets riders through.
- The students are always in front of Drona, never beside him, so the shot past them
  reads as a choice.
- Drona's model reads as an old teacher at 12 m, in the same light as Bhishma.
- The chapter ends, hands the path totals to the runner, and the runner's end card
  shows them.
