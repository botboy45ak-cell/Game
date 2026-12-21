# Chapter 6 — THE BOY IN THE CIRCLE

## The story this chapter has to carry

Abhimanyu, Arjuna's son, is sixteen. He knows how to break into the chakravyuha,
the spinning ring of warriors, because he heard his father tell it, still in his
mother's womb. He does not know how to break out. He goes in alone, holding the
gap for the whole army behind him, and the gap closes.

Arjuna is not there. When he hears, he is already far away, and he rides for the
ring knowing what he will find.

The chapter is not a rescue. The player cuts a way through the ring, steps through
it, and finds the middle empty of everyone except a boy who is already down. The
win condition is reaching him. The win card is grief, not triumph.

This is the first chapter where the game's own skill loop turns against the
player: it is a shooting chapter, and shooting well is not enough.

## The mechanic

Rules live in `scripts/world/ring.gd` so they can be checked without a viewport
(`tools/ring_check.gd`, run in CI by `.github/workflows/rules-check.yml`).

- Twelve spokes of warriors stand in a ring round the middle of the field.
- A spoke takes two arrows. The first weakens it, the second cuts it down.
- Each cut spoke leaves an arc of open ground, `GAP_PER_SPOKE` (0.62 rad).
- The player can step through once the open arc reaches `PASS_GAP` (2.4 rad),
  which is four cut spokes.
- Every `HEAL_EVERY` seconds (9 s) one half-cut spoke is put back up, so the ring
  is always fighting back and plinking one spoke does not work.
- At `SEAL_AT` (40 s) the ring seals. After that no arrow cuts anything and the
  chapter can only end with the ring closed.

So the player needs eight clean arrows in forty seconds while the ring repairs
itself, and must choose between widening one gap and keeping three spokes down.

## The beats

1. **0 s.** Wide shot: the ring turning, spears up, nothing of the middle
   visible. Krishna: "They have closed the wheel. He is inside it."
2. **6 s.** Arjuna's own voice, quiet: "He is sixteen."
3. **12 s.** First spoke falls; the ring turns faster and the gap shows for a
   moment. Krishna: "Wide enough to see him through. Not wide enough to reach him."
4. **24 s.** Half the time gone. Karna's voice from the ring: "The boy's father
   is not coming."
5. **40 s.** The ring seals. The gap shuts. Camera pulls up over the closed
   circle and holds.
6. **Through, before the seal.** The camera walks the open arc, the ring slides
   past on both sides, and the middle is empty of standing men. One boy on the
   ground, bow out of his hand.
7. **Card.** "Abhimanyu does not get up." / "Krishna: We were not late by
   minutes. We were late by a war."

## What the scene needs

- `scenes/chapter6.tscn` + `scripts/chapter6_ring.gd` doing the drawing: twelve
  men on a circle at radius 14 m, a turning ring, the middle kept hidden by the
  bodies until the gap opens.
- The gap is drawn from the cut spokes: the ring turns, so the open arc moves.
- One arrow at a time, drag to aim, release to shoot, same as chapters 2 and 5.
- Abhimanyu on the ground in the middle (`base_human_knight` until a model
  exists), lying still, invisible from outside until the player is through.
- A final shot from above, so the closed circle is the last thing seen.

## Open questions

- Should a perfect run (through with more than ten seconds left) give a small
  extra beat, such as Abhimanyu's bow being picked up? It costs nothing and
  rewards skill without changing the ending.
- Karna speaks from the ring here. His voice is used once more in chapter 8, so
  keep the lines short and cold.
