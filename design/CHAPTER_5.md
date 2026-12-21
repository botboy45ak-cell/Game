# Chapter 5: "The Man Who Never Misses"

Beat sheet for the sixth chapter. Follows chapter 4, "Before the Sun Sets".
Same rules as chapters 0-4: built in code plus the character models, no cutscene
longer than a beat, every beat playable with one thumb, and the path totals keep
counting.

## What changes for the player

Chapters 2 to 4 all let the player shoot at men who stand still or walk. Chapter 5
makes the player defend: Karna shoots back. New mechanic: an arrow flies at Arjuna
and the player shoots it down in the air. If it reaches him, he takes a wound. Three
wounds and the chapter is lost. The player cannot win by shooting Karna, only by
surviving his volleys and taking the one opening at the end.

## The story, in plain lines

Karna has sworn to kill Arjuna and has the bow to do it. He does not hide and he
does not need a wall: he stands in the open and shoots. Krishna tells Arjuna the
truth of the moment: the man who never misses can be beaten only by a man who waits
for the one arrow that matters. Arjuna lets the volleys come, breaks them in the
air, and takes the last shot when Karna's bow is empty for a breath.

## Beats

| # | Scene | What the player does | What it teaches |
|---|---|---|---|
| 1 | Two chariots face each other at dusk, the field empty between | Four short lines from Arjuna and Krishna | This is the one man equal to him |
| 2 | Karna draws and looses | Shoot the arrow down before it reaches you | Defence is a shot too |
| 3 | Two arrows in the air at once | Pick the one that will land first | Read, then act |
| 4 | Karna steps closer, faster volleys | Break three in a row without a wound | Rhythm |
| 5 | Karna's bowstring snaps, he reaches for another | Take the shot | The opening is short |
| 6 | End card with the path totals and the vow kept | Tap on | The path keeps counting |

Lines, short enough for a phone:

- Krishna: "He does not hide. He never has."
- Karna: "Arjuna. Look at me, not at your brothers."
- Arjuna: "He is faster than I am."
- Krishna: "Then be the one who is still there when he is empty."
- Karna: "One of us does not leave this field."
- Arjuna: "Not today."

## The rules of the chapter

- Chapter length: about 75 s of play, from the first volley to the opening.
- Arjuna has three wounds. An arrow that reaches him takes one. A shot down arrow
  costs nothing but time.
- Volleys: one arrow every 3.2 s at first, two at once from 20 s, a burst of three
  from 45 s, then the empty-bow beat at 60 s. The first gaps are wide so a player
  meeting the mechanic has time to read the arrows.
- Incoming arrows fly for about 1.1 s and are hittable in the last 0.6 s, while
  they are close enough to read. A hit splits the arrow into two halves that fall.
- The opening: Karna's string snaps at 60 s and he is still for 4 s. One clean shot
  in that window wins; missing it means the chance is lost and the chapter ends in
  a loss card.
- The path totals keep counting: this chapter adds one Duty or Devotion answer at
  the opening, the same shape as chapter 1.

## What it needs built

1. `scenes/chapter5.tscn` and `scripts/chapter5_duel.gd`, reusing the camera, aim
   cone and draw path the other chapters have.
2. `scripts/world/volley.gd`: the rules half of the duel, with no drawing in it:
   the volley schedule, the break window, the wounds, and the opening. Checked by
   `tools/volley_check.gd`, the same way `gap_watch.gd` is checked.
3. `scripts/world/split_arrow.gd`: the two halves and a small dust burst when an
   arrow is broken, using `scripts/world/bursts.gd`.
4. A Karna model. Same pipeline as Bhishma and Jayadratha:
   `design/KARNA_SPEC.md`, `blender/build_karna.py`, `design-karna.yml`. Tall,
   bare headed, gold earrings, black and gold armour, a sun red sash, a long bow.
   He stands on his own chariot, four horses.
5. A wound readout in the HUD beside the draw bar: three small marks that go out
   one by one, so the player can see what a miss costs.

## Checks before it counts as done

- `godot --headless --path . --script tools/volley_check.gd` prints PASS.
- An incoming arrow is hittable in the last 0.6 s and not before, and a break reads
  as two halves falling.
- Three arrows that reach the player end the chapter in a loss card.
- The opening at 60 s is the only way to win, and one shot in it ends the chapter.
- The HUD shows the wounds and the draw bar together without overlapping.
- Renders at four points of the 75 s look like the same dusk chapter 4 ends in.

## Notes

- Karna is named once before this chapter, in chapter 3, by Drona. Beat 1 has to
  make him a person in two lines, not a legend.
- No history lesson and no long speech. The chapter is about the wait, and the wait
  has to be felt in the hands.
- Keep the same HUD shape as chapters 3 and 4, with the wound marks added.
