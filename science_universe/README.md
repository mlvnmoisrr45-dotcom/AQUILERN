# SCIENCE UNIVERSE — Animated Cell Demo

A five-second, 960×540, 24 fps coded animation preview built with Python and Pillow, rendered by GitHub Actions.

## What moves
- The cell membrane and camera framing gently shift.
- The nucleus pulses and the DNA strands move.
- Mitochondria drift, rotate, and show animated inner folds.
- Ribosomes travel around the nucleus.
- Membrane channels open and close.
- Molecular particles drift through the cytoplasm.

The preview uses procedural shaded geometry rather than stock photos or a slideshow. The repository also contains `blender_scene.py`, an expanded Blender 3D scene source for future higher-detail rendering.

## Audio
A generated, low-level environmental sound bed with soft fluid-like movement and sparse bubble transients. There is no narration and no music. These are designed sound effects, not recordings of actual cellular sounds.

## Render
Pushing changes to `science_universe/` or manually starting **Render Science Universe 3D Demo** launches the workflow. The MP4 and preview are uploaded as the `SCIENCE-UNIVERSE-3D-DEMO` artifact.

## Files
- `render_procedural_demo.py`: fast animated preview renderer.
- `blender_scene.py`: expanded Blender 3D scene source.
- `create_ambience.py`: ambient sound generator.
- `.github/workflows/render-science-universe.yml`: automated render and artifact upload.
