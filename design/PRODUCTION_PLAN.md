# Kurukshetra game: full production plan (quality first)

Repo: github.com/botboy45ak-cell/Game (public) | Branch: `arena/83d40965-game` | Engine: Godot 4.4, Android first.
Owner: Anmol. Heavy Blender / Godot builds run on GitHub Actions (free for this public repo). The repo is the source of truth.

## 1. Quality bar (nothing is "done" unless it passes)

- Characters: side-by-side check against the approved concept art (`design/arjuna_v2.png`,
  `design/krishna_v3.png`). No T-pose, no floating armor, no boxy blocks. Layered costume,
  trim, emblems, face, hair, bow/quiver as in the concept. Checked on a real render.
- Scenes/maps: checked on a real in-game screenshot (not a claim). Bright, clear, readable,
  no missing pieces, no dark frames.
- Gameplay: every milestone ships as an APK and is playable on Anmol's phone.
- Assets: only CC0 or clearly licensed; add THIRD_PARTY_NOTICES entries.
- One piece at a time, small enough to finish, commit, verify, move on.

## 2. What exists (2026-12-20)

- Godot prototype "Ash and Lira" (old story code: main.gd, player.gd, enemy.gd, hud.gd).
- Design docs: `design/GAME_DESIGN.md` (Kurukshetra story, 8 chapters), `design/CHARACTER_DESIGN.md` (cast, rig, expressions, movement).
- Concept art: arjuna_v2/v3, krishna_v2/v3.
- Arjuna model pipeline: `blender/build_arjuna.py` + `design-arjuna.yml` CI -> renders + GLB. v6 is bad; a Code chat is fixing it (Arjuna v7). Do NOT edit those two files while that chat runs.
- APK CI: `android-apk.yml` builds `AshAndLira.apk` on every push to the branch.
- Story decision: build the Mahabharata game described in the design docs (Arjuna + Krishna). The old Ash and Lira name/story is being replaced.

## 3. Cast (in build order)

1. Arjuna (player) - Code chat now.
2. Krishna (guide): blue skin, dark wavy hair, peacock-feather crown, yellow silk dhoti with gold border, flower garland, armlets/necklace, flute.
3. Bhishma (boss, ch.2): silver-white armor, white beard, bow, chariot.
4. Karna (ch.5): gold armor, sun-banner, bow/spear.
5. Duryodhana (ch.6): dark red/black mace armor.
6. Bhima (ch.6 ally): heavy build, mace.
7. Abhimanyu (ch.3): young, lighter armor.
8. Common soldiers (Kaurava / Pandava ranks): low-poly, instanced for armies.
Each: concept spec -> build script -> CI render check -> GLB in `assets/characters/`.

## 4. Maps / scenes

- Kurukshetra plain (dawn, noon, dusk): flat ground, dry grass, distant hills, two armies, banners, chariots, dust, sun as timer.
- Pandava camp (chapter 0/1): tents, fires, chariots.
- River / lake (ch.5 Karna wheel, ch.6 Duryodhana lake).
- Chariot cockpit view (ch.4, ch.0 with Krishna).
Order: plain first, then camp, then lake.

## 5. Animations (shared humanoid rig)

- Locomotion: idle, walk, run, sprint, strafe, turn, jump start/air/land.
- Combat: 3-hit sword combo, heavy strike, block, dodge roll, hit, death; bow draw, hold, release, reload.
- Krishna: flute, reins, teaching gesture, walk beside, blessing; divine float.
- Expressions: doubt, determination, grief, anger, joy, serenity, awe (shape keys on face).
- Plan: reuse CC0 Quaternius animations where possible, add Kimodo later if a GPU is available (not required).

## 6. Milestone 1 slice (chapters 0-2)

- Ch.0: walk-and-talk on the plain between the armies, camera control, Krishna dialogue.
- Ch.1: Gita dialogue with 3 answers, camera sweeps, resolve beat.
- Ch.2: Bhishma archery duel: hold to draw, aim, wind, release; Bhishma falls.
- Shared: touch controls, HUD (health, arrow, sun timer), real APK.

## 7. Lanes (parallel work, avoid file clashes)

- Lane A (Code chat): Arjuna final v7. Do not touch build_arjuna.py / design-arjuna.yml while it runs.
- Lane B: Krishna (spec -> build_krishna.py -> design-krishna.yml -> renders).
- Lane C: world/maps (Godot scenes for plain/camp/lake + screenshot check workflow).
- Lane D: cast beyond Krishna (Bhishma, Karna, others, soldiers).
- Lane E: animations and expressions.
- Lane F: chapter gameplay M1 (dialogue, archery duel, HUD).
- Lane G: polish, audio, phone test, release.

## 8. Work loop

One piece at a time, small enough to finish in one go. Verify with a real render or screenshot, commit, then start the next piece.

## 9. Status

- [x] Plan committed to repo
- [ ] Krishna: spec + build script + first CI render
- [ ] World: Kurukshetra plain scene in Godot with screenshot check
- [ ] Bhishma model
- [ ] M1 gameplay loop
