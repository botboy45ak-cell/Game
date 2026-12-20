# Game Plan

## 1. Reality check on the target games

PUBG, GTA, God of War, and Free Fire are built by teams of dozens to hundreds of
people over several years, with budgets from millions to hundreds of millions of
dollars. A solo developer with no budget cannot build those games at that
scale. What we can do is build a smaller game that uses the same ideas and looks
good, and grow it over time.

| Big game | What we can realistically build | Scope |
|---|---|---|
| PUBG / Free Fire | Small-arena multiplayer shooter (2–8 players per match), low-poly stylized | Medium |
| GTA | Small open district with driving and missions | Large |
| God of War | Third-person action game with combat and one boss | Medium–large |

## 2. Recommended first game

**Stylized third-person action game with one arena** (a "God of War-lite"):
- Third-person character with running, jumping, dodging, and melee combat.
- 3–5 enemy types, one boss, and one small level with lighting and effects.
- Good-looking visuals from lighting, shadows, bloom, and a stylized art style, not
  from heavy detail that needs a big team.
- Later: optional online co-op or a small multiplayer arena mode.

Why this one: it is achievable solo, it looks impressive on screen, and the same
core (character controller, combat, enemy AI, lighting) is reused by almost every
other genre we might choose later.

## 3. Tech stack (all free)

- **Engine: Godot 4** (free, open source, strong 3D, runs on Windows, Linux, Mac, Android).
  - Alternative: **Three.js in the browser** if we want it playable from a link with no install.
  - Unity or Unreal are also free to start, but they're heavier to learn and have licensing terms.
- **Art**: free packs from Kenney, Quaternius, and Poly Haven (check each license),
  plus procedural geometry. AI-generated art for concepts and textures if needed.
- **Audio**: free sounds from freesound.org and Kenney (check licenses), or simple
  synthesized effects.
- **Code and version control**: GitHub (this repo) with commits and branches.
- **Project management**: a free Trello or GitHub Projects board.

Decision needed: **Godot (native game, best for PC/Android)** or **Three.js
(browser game, easiest to share)**.

## 4. How to make it available to everyone

| Platform | Cost to start | Notes |
|---|---|---|
| Browser (itch.io, GitHub Pages) | Free | Anyone can play with a link. Best first release. |
| PC download (itch.io) | Free | Windows, Linux, and Mac builds, free to host. |
| Android APK (itch.io, direct download) | Free | Can be shared without the Play Store. |
| Google Play | $25 one-time | Official Android store. |
| Steam | $100 per game | Largest PC audience. Later, once we have a following. |
| iOS App Store | $99 per year | Later, if there's demand. |

Plan: **release free on itch.io first**, then decide on Steam or Play Store based
on what players respond to.

## 5. How we earn money (no investment)

1. **Free game with optional support**: itch.io pay-what-you-want, plus donations on Ko-fi or Patreon.
2. **Ads**: rewarded ads on Android (AdMob), or ad revenue from browser portals (CrazyGames, Poki) if we go browser-based.
3. **Cosmetic items** (skins, outfits) once there's a player base, if the game has online play.
4. **Sell the assets or the tools** we make (models, shaders, templates) on itch.io or the Godot Asset Library.
5. **Devlog and tutorial videos** on YouTube, which earn ad revenue and bring players.
6. **Game jams** with prizes to build a portfolio and an audience.

Honest expectation: income from a free indie game is usually small at first. Most
of it comes from a loyal audience built through regular updates and devlogs.

## 6. How we manage the project

- **Milestones**, one at a time, each playable on its own:
  1. Prototype: player moves, jumps, attacks, and one enemy.
  2. Vertical slice: one polished level, one boss, lighting, sound, and menus.
  3. Alpha: 3–4 levels, full enemy set, save system.
  4. Beta: testing, bug fixing, balance, and performance tuning on low-end devices.
  5. Release: itch.io page, trailer, devlog, and community setup.
- **Scope rule**: each milestone must be playable before adding the next one.
- **Work loop**: plan a small task, build it on a branch, test it, commit, and
  repeat. I can write code, run tests, and commit here. You make the creative calls
  and test on your own machine.
- **Weekly review**: check progress against the milestones and cut features that
  are not working.

## 7. Next decisions for you

1. **Engine**: Godot (native PC/Android game) or Three.js (browser game)?
2. **Platform for first release**: browser, PC, or Android?
3. **Art style**: stylized/cartoon (recommended for solo work) or realistic?
4. **Time you can give per week**: this tells us how big the milestones can be.
5. **Multiplayer**: start single-player (recommended), or plan for online play from the start?
