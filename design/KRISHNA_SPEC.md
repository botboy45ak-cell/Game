# Krishna build spec (for `blender/build_krishna.py`)

Concept: `design/krishna_v3.png` (mood and detail), `design/krishna_v2.png` (look).
Style must match Arjuna: stylized 3D, clean shapes, rich materials, no floating parts.

## Must look like (checked side by side with krishna_v3.png)

- Skin: deep blue (traditional iconography), smooth, slightly glossy.
- Face: calm, gentle smile, dark brows, large expressive eyes, thin tilak mark on the forehead.
- Hair: long dark wavy hair falling to the shoulders and back, with a top section under the crown.
- Crown: tall gold crown with a fan of peacock feathers behind it (5 to 7 feathers with blue-green eye spots), small gold ornaments and gems.
- Jewelry: gold earrings, gold necklace with green gem, gold armlets on both upper arms, gold bracelets on both wrists, gold anklets.
- Costume: saffron-yellow silk dhoti with a gold border and pleated front, a saffron angavastram (stole) draped over the left shoulder and hanging back, gold-embroidered waist belt with a green gem.
- Garland (vaijayanti): thick flower garland from neck to waist, white and orange marigold clusters with green leaves.
- Flute (bansuri): bamboo flute tucked at the waist sash.
- Pose: standing calm, one hand on the reins (right hand forward), left hand relaxed near the hip. Not T-pose.

## Pipeline

1. Base body: the same CC0 Quaternius Universal Base Characters pack that Arjuna's workflow downloads, Regular_Male (leaner, closer to Krishna's slim build). Workflow: `.github/workflows/design-krishna.yml`, same download and SHA-256 check as `design-arjuna.yml`.
2. Build script: `blender/build_krishna.py`, modelled on Arjuna's script (pose, surface-fit armor, bindings, shape keys, renders, GLB export).
3. Export: `assets/characters/krishna_v1.glb` (or next version). Renders: `design/renders/krishna_v*_front.png`, `_threequarter.png`, `_back.png`, `_face_*.png`.
4. CI commits the renders and GLB back to the branch. Review the real renders against the concept before calling a version done.

## Quality gates (same as Arjuna)

- No T-pose, arms relaxed in a natural pose.
- No floating jewelry or cloth: everything fits the body surface and is bound to the rig.
- Crown, feathers, garland and dhoti must be shaped meshes, not blocks or spheres.
- Face must read as a calm young man at normal viewing size.
- Add the base model source and license to THIRD_PARTY_NOTICES.md.
