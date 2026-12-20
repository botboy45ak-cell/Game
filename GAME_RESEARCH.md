# Research: God of War-style games

Date of research: 2026-12-20

## A. What is reliable (from developer talks and Digital Foundry analysis)

Source: Santa Monica Studio and Digital Foundry coverage of God of War (2018).
- **Physically Based Rendering (PBR)**: materials (leather, stone, ice) react to light realistically.
- **Pose-space deformation**: muscles and cloth deform naturally with poses. Previously used mainly in film.
- **Accurate facial rig**: many facial joints for micro-expressions. Ragnarok added more joints to Kratos's face.
- **One continuous camera ("no-cut")**: no camera cuts during story scenes, so the camera must move like a documentary camera.
- **Volumetric lighting and fog**: light shafts and atmosphere, which is expensive but central to the look.
- **Deferred rendering, dynamic lights, bounce lighting, per-object motion blur.**
- **GPU particles** for sparks, ash, and magic.
- **Companion AI** (Atreus) that moves, fights, and talks believably, built as core systems rather than scripted moments.
- **Level design with verticality**: arenas that require jumping and climbing.
- **Background streaming**: the world loads while the player moves, so there are no loading screens.

## B. Engine and physics (what we know and what we don't)

- **Decima** is Guerrilla Games' proprietary engine (Horizon, Death Stranding). Source: Wikipedia.
  - Forbidden West moved from a proprietary physics system to the open-source **Jolt** physics engine (Wikipedia).
- **God of War's engine** is Santa Monica Studio's proprietary in-house engine, not licensed. Sony has not published its technical details.
- **Physics middleware**: Havok is widely used by AAA studios. We did not confirm that God of War uses Havok. One article claims it does, but its sources are weak.
- **Weak sources, not used for decisions**: a few blogs describe "Kinetica" and "Kratos Rig" details. These conflict with the developer talks and may be made up. Do not rely on them.

## C. Characters and story systems

- Full character performance capture, with motion capture for actors plus cinematic camera direction.
- Facial animation and cinematic blocking are tuned together.
- Story is built into gameplay: the companion, the camera, and the environment all tell the story while the player fights.
- Character growth (new weapons, abilities, and skills) is tied to progression systems.

## D. What we can realistically use (free or cheap)

| Need | Option | Cost | Notes |
|---|---|---|---|
| Photorealistic assets | **Quixel Megascans** (Fab) | Free (announced 5 Nov 2026) | ~23,000 scanned assets. Standard License allows use in any engine and commercial games. Cannot resell or redistribute the raw files. |
| Engine with photorealistic rendering | **Unreal Engine 5** | Free to start; royalty applies after large revenue (verify current terms) | Best free option for photorealism. Nanite, Lumen, and Megascans integrate well. |
| Lightweight alternative | Godot 4 | Free, open source | Good for stylized games; photorealism is limited. |
| Browser alternative | Three.js | Free | Can look good, but not photorealistic. |
| Character models and animation | Mixamo (Adobe, free with account), Blender (free) | Free | Rigging and basic animation. Facial performance capture is not free. |
| Physics | Built into Unreal (Chaos) or Godot (Jolt in Godot 4.4+) | Free | Enough for ragdolls, destruction, cloth, and vehicles. |

## E. What this means for our project

1. **Photorealism is a real engine decision.** Three.js cannot reach that level. Unreal Engine 5 can, using Megascans and Lumen lighting.
2. **God of War-level quality needs a team and years.** A solo developer can build a short, cinematic, photorealistic prototype or one chapter, but not a 40-hour game.
3. **Our build can copy the systems, not the scale:**
   - Character controller with combat, dodge, and combo system.
   - Companion AI for one character.
   - One continuous camera for one fight or one short chapter.
   - PBR materials, volumetric fog, and good lighting.
   - Story told through a few cinematic moments and a simple progression system (new abilities and weapons).
4. **Suggested first milestone:** a 5–10 minute vertical slice with one boss fight, one companion, a cinematic opening, and visible character growth.

## F. Open decisions for the user

1. Engine: **Unreal Engine 5** (photoreal, heavier, needs a capable PC) or **Godot** (lighter, less photoreal)?
2. Scope of the first vertical slice: one fight plus a short story, or one full chapter?
3. Do you have a PC capable of running Unreal Engine 5? (A GPU with at least 8 GB of VRAM is recommended.)

## G. Update: the game must run on Android phones (2026-12-20)

### Engine comparison for Android

| Criterion | Unity 6 (URP) | Unreal Engine 5 | Godot 4.6 |
|---|---|---|---|
| Mid-range Android performance | Best (tuned for it) | Needs heavy custom work | Good |
| Nanite / Lumen on phones | Not needed (baked and real-time lights) | Nanite not supported on mobile. Lumen is experimental on high-end phones only. | Not available |
| Royalty / cost | Free under $200k revenue + funding per 12 months (official Unity terms). Pro needed above that. | Free until $1M lifetime gross per product, then 5%. Epic Games Store sales are royalty-free. | Free, MIT license |
| Ad SDKs (AdMob etc.) | Official packages | Community plugins | Community plugins |
| Fit for "high-end on a phone" | Best balance | Best visuals but risky on most phones | Good for stylized, weaker for high-end 3D |

Source notes: Unity terms from unity.com's official editor terms page. Unreal royalty terms from unrealengine.com/license. Mobile limits for Nanite and Lumen from Epic's own documentation. Unity Pro prices and the Godot ranking come from secondary articles, so verify them before you commit.

### Recommendation for a phone game

**Unity 6 with the Universal Render Pipeline (URP), targeting Android.**
- It is the engine most high-end mobile games use, and it runs well on mid-range phones.
- It is free for us at our current revenue.
- Megascans assets work in Unity under the Standard License.
- High-end on a phone means "very good for a phone," not PC-level photorealism. Plan for:
  - Baked lighting plus one real-time sun with soft shadows.
  - PBR materials, reflection probes, and bloom at a modest level.
  - Stylized or semi-realistic characters with a good facial rig.
  - A target of 30 fps on mid-range phones and 60 fps on high-end phones.
  - Level streaming instead of one huge scene.

### What I can and cannot do here

- I can write Unity C# scripts, scenes, prefabs, and project settings as files, and commit them to this repo.
- I cannot install Unity or Android Studio in this sandbox, because the sandbox only reaches GitHub, npm, and PyPI. So you would install Unity Hub, Unity 6, and the Android build tools on your own PC, and build the APK there.
- Testing loop: I push the project to the repo, you pull it in Unity, build an APK, install it on your phone, and send back what you see.
- For a quicker check without installing anything, I can also build a lightweight browser version that you install on Android as a web app. It looks less impressive, so it's a stopgap.

### Decisions needed

1. Do you have a PC that can run Unity 6 (8 GB RAM minimum, 16 GB better, and a dedicated graphics card)?
2. Your phone's model and Android version, so we can set the target quality.
3. Do you accept "very high-end for a phone" instead of PC-level photorealism?

## H. Decision update (2026-12-20): Godot 4.4 with cloud APK builds

Section G recommended Unity. That is superseded for this project because:
- Unity's cloud builds (GameCI) need a Unity Personal license file, which must be created in Unity Hub on a computer. The user has only a phone.
- Godot 4.4 is MIT-licensed and free. GitHub Actions can download the engine and export a debug APK with no secrets.
- The build runs on GitHub's servers and publishes the APK to a public Release page that opens in a phone browser.

Verified in this project:
- Workflow `.github/workflows/android-apk.yml` runs on each push to `main` or `arena/**`.
- Latest successful build: release `build-2`, APK `AshAndLira.apk` (about 27 MB).
- The APK has not yet been tested on a real phone. Runtime bugs are possible.

NVIDIA Kimodo (text-to-motion) was reviewed but is not used yet. It needs an NVIDIA GPU with about 17 GB of VRAM, or a CPU text encoder with under 3 GB. It also needs a Hugging Face token and access to a gated Llama model. Use it later on a GPU machine or cloud GPU, if available.

Realistic visual target on a phone with Godot: stylized, high-end lighting and effects. It is not PC-level photorealism.
