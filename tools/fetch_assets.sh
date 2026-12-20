#!/usr/bin/env bash
# Fetches the CC0 assets the game needs at build time. Nothing here is committed
# to the repo: CI downloads it into assets/ before the Godot import.
set -euo pipefail

mkdir -p assets/textures assets/hdri assets/nature assets/animals

# Poly Haven, CC0: dry ground texture and a dawn sky.
if [ ! -f assets/textures/dry_mud_field_diff_1k.jpg ]; then
  curl -fsSL -o assets/textures/dry_mud_field_diff_1k.jpg \
    https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/dry_mud_field_001/dry_mud_field_001_diff_1k.jpg
fi
if [ ! -f assets/hdri/kiara_2_sunrise_1k.hdr ]; then
  curl -fsSL -o assets/hdri/kiara_2_sunrise_1k.hdr \
    https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/kiara_2_sunrise_1k.hdr
fi

# Kenney Nature Kit, CC0: grass, rocks and a few trees.
if [ ! -d /tmp/kenney-nature ]; then
  curl -fsSL -o /tmp/kenney-nature.zip \
    "https://github.com/WaviestSun/atelier-packs/releases/download/packs-2/kenney_nature-kit.zip"
  unzip -q -o /tmp/kenney-nature.zip -d /tmp/kenney-nature
fi
for f in grass_large plant_bushSmall rock_smallA rock_smallB rock_smallC rock_smallD rock_largeA rock_largeB tree_simple; do
  cp "/tmp/kenney-nature/Models/GLTF format/$f.glb" assets/nature/
done

# Quaternius Farm Animal Pack, CC0: the horse for the chariot.
if [ ! -f assets/animals/horse.glb ]; then
  curl -fsSL -o assets/animals/horse.glb \
    https://huggingface.co/datasets/codepawl/quaternius-glb/resolve/main/engine/farmanimal__Horse/farmanimal__Horse.glb
fi

ls -la assets/textures assets/hdri assets/nature assets/animals
