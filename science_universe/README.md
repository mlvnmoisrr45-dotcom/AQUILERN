# SCIENCE UNIVERSE — 3D Cell Animation Demo

A 20-second, 1280×720, 24 fps procedural 3D animation rendered with Blender in GitHub Actions.

## What moves
- Cell membrane shell rotates gently.
- Nucleus pulses and its nucleolus remains visible.
- Four mitochondria rotate; inner cristae are modeled as separate ridges.
- Eighteen ribosomes travel around the nucleus.
- DNA double helix rotates, including animated base-pair assembly.
- Molecular particles drift through the cytoplasm.
- Camera moves through the cell interior.

## Audio
A generated, low-level environmental sound bed with soft fluid-like movement and sparse bubble transients. There is no narration and no music. These are designed sound effects, not recordings of actual cellular sounds.

## Render
Pushing changes to `science_universe/` or manually starting **Render Science Universe 3D Demo** launches the workflow. The MP4 and preview are uploaded as the `SCIENCE-UNIVERSE-3D-DEMO` artifact.

## Local render
```bash
blender -b -t 2 --python science_universe/blender_scene.py
python3 science_universe/create_ambience.py
ffmpeg -framerate 24 -i output/science-universe/frames/frame_%04d.png -i output/science-universe/cell_ambience.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest output/science-universe/SCIENCE_UNIVERSE_Cell_Demo.mp4
```
