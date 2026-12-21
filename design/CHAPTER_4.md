# Chapter 4: "Before the Sun Sets"

Beat sheet for the fifth chapter. Follows chapter 3, "The Teacher's Wall".
Same rules as chapters 0-3: built in code plus the character models, no cutscene
longer than a beat, every beat playable with one thumb, and the path totals keep
counting.

## What changes for the player

Chapters 2 and 3 taught the shot and the timing. Chapter 4 gives the player
something new: a limit. The sun is going down, there is one target for the day,
and there are fewer arrows than there are men in the way. The player has to spend
shots carefully and still be fast.

## The story, in plain lines

Jayadratha held the line that let Abhimanyu die. Arjuna has sworn to take him
before the sun sets, or he will not see another night. Jayadratha hides behind a
wall of soldiers, sent to keep him alive until dark. Krishna watches the sky.

## Beats

| # | Scene | What the player does | What it teaches |
|---|---|---|---|
| 1 | The sun is low, the sky already gold | Four short lines from Arjuna and Krishna | Today ends with one name |
| 2 | A wall of soldiers in front, Jayadratha hidden behind | Read the wall, find where he shows | Look before you shoot |
| 3 | Eight arrows in the quiver, twelve men in the wall | Shoot the wall down without wasting one | Scarcity: every arrow counts |
| 4 | Jayadratha steps out, a shot is called | Hit him | The reward for the wall |
| 5 | The sun drops behind cloud, the enemy cheers | Hold, do not shoot while the light is gone | Read the trick |
| 6 | The cloud passes, the sun returns for a moment | Take the last shot | The save is in the timing |
| 7 | End card with the path totals | Tap on | The path keeps counting |

Lines, short enough for a phone:

- Arjuna: "The sun is going. His name goes with it."
- Krishna: "Then do not waste an arrow on a soldier."
- Arjuna: "Eight arrows. Twelve men."
- Krishna: "Choose the ones who matter."
- Jayadratha: "The light is gone. The day is mine."
- Krishna: "Wait. The sky is not finished."
- Arjuna: "For Abhimanyu."

## The rules of the chapter

- Chapter length: 90 s of play, with the sun visibly moving the whole time.
- Arrows: 8. Clearing a soldier in the wall costs one; a miss costs one.
- The wall: 12 soldiers in two ranks; only the front rank can be hit, and only
  the gaps in it let the arrow through to the second rank.
- Jayadratha: stands behind the wall, seen between two soldiers about a third of
  the time. He can be hit only while he is visible, and that shot ends the chapter.
- The cloud beat: at 60 s the light goes out for 6 s. Shots during that time still
  cost arrows but cannot hit Jayadratha. He steps out and gloats.
- The last shot: after the cloud, the sun returns for 4 s only. One clean shot in
  that window wins. Nothing after it.

## What it needs built

1. `scenes/chapter4.tscn` and `scripts/chapter4_sunset.gd`, using the same camera,
   aim cone and draw path chapter 3 already has. The shooting code moves into
   `scripts/world/shooting.gd` so chapters 2, 3 and 4 share one block.
2. `scripts/world/daylight.gd`: a sun that runs a real arc in the sky with a colour
   ramp from gold to red, and a sky that darkens with it, driven by one number
   from 0 (noon) to 1 (dark).
3. `scripts/world/wall.gd`: the two ranks, each soldier either standing, hit or
   leaning, with the gaps that decide which shots pass.
4. A Jayadratha model. Same pipeline as Bhishma: `design/JAYADRATHA_SPEC.md`,
   `blender/build_jayadratha.py`, `design-jayadratha.yml`. Rides a chariot, red and
   gold, helmet with a sun crest.
5. A cloud that crosses the sun: a real object in the sky, moving, that drops the
   light for six seconds.

## Checks before it counts as done

- The sun's drop is visible in a still frame at three points of the chapter.
- An arrow that hits the wall stops there; one through a gap passes.
- Jayadratha can only be hit while he is out, and one hit ends the chapter.
- The 8 arrows really run out, and the chapter fails cleanly if they do.
- Renders at three points of the 90 s look like evening, not like the morning
  chapter 3 uses.

## Notes

- Jayadratha is a name the player has heard in chapter 2 and 3 only in passing, so
  beat 1 has to say who he is in one line, without a history lesson.
- Abhimanyu is named once, at the end. The chapter is about the vow, not the grief.
- Keep the same HUD shape as chapter 3: arrows left, the sun, what is at stake.
