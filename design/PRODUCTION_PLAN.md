# Kurukshetra game production plan

Goal: a Godot 4.4 Android game, "Kurukshetra: The Bow and the Charioteer", a Mahabharata retelling with Arjuna as the player and Krishna as the guide. Milestone 1 is chapters 0 to 2.

## Lanes

- Lane A: Arjuna model (Code chat "Arjuna character model v7"). v8 done and in the world. v9 polish running.
- Lane B: Krishna (spec written: design/KRISHNA_SPEC.md). Build starts in a new Code chat as soon as the Arjuna chat is free (only one chat can run at a time).
- Lane C: world scene (this loop): terrain, sky, armies, chariot, hero placement, review frames from CI.
- Lane D: cast beyond Krishna (Bhishma, Karna, Duryodhana, Bhima, Abhimanyu, soldiers).
- Lane E: gameplay (chapters 0 to 2, dialogue, bow, chariot driving).

## Status 2026-12-20 23:35 IST

- Arjuna v8: 2.21 MB GLB, red lacquer plates with steel trim, short kilt with tassets, bare shins with leather straps, sandals, topknot, beard, recurve bow and quiver on the back. Renders checked: design/renders/arjuna_v8_*.png. In the world scene beside the chariot: design/world/world_08.png.
- Arjuna v9 (running): flatter tassets, engraved plates, diagonal quiver, wider hair, open-toed sandals, duller steel.
- World: dry plain with Poly Haven ground and dawn HDRI, Kenney grass, rocks and trees in flat dry colours, low hills, fog blended horizon, two armies of the rigged CC0 base character in blue and red with spears, shields and helmets, two chariots with the CC0 Quaternius horse on the Walk clip, Arjuna v8 standing by the main chariot.
- Next world tasks: bigger helmet that sits on the soldier's head (radius about 0.22 at y about 1.6), army grid 9x5 for phone speed, a better chariot body (the cart is still a plain box), then Krishna in the scene when his model lands.
