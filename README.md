# Ash and Lira

A third-person action game prototype for Android, built with Godot 4.4.

## Play on your Android phone (no computer needed)

1. Open the repository's **Releases** page in your phone's browser.
2. Open the newest release named `Ash and Lira build N`.
3. Tap `AshAndLira.apk` to download it, then tap it to install.
   Android may ask you to allow installs from your browser. Allow it once.

Every push to `main` or `arena/**` builds a new APK automatically on GitHub's servers.

## Controls

- Touch: left joystick to move, drag the rest of the screen to look, ATTACK and JUMP buttons.
- Keyboard (desktop testing): WASD or arrows, Space to jump, J or Enter to attack, drag the mouse to look.

## Game so far

- Ash, a blade-smith, and his apprentice Lira seek the Ember Crown.
- Collect 14 ember orbs. Each one raises Ash's power, damage, and health.
- Defeat frost raiders and survive their attacks.

## Project layout

- `project.godot`: engine settings.
- `scripts/main.gd`: world, lighting, sky, orbs, enemy spawning, story beats.
- `scripts/player.gd`: Ash's movement, camera, combat, and power-ups.
- `scripts/enemy.gd`: enemy AI and combat.
- `scripts/hud.gd`: health, score, messages, and story text.
- `scripts/touch_controls.gd`: on-screen joystick and buttons.
- `export_presets.cfg`: Android export settings.
- `.github/workflows/android-apk.yml`: builds the APK in the cloud.
