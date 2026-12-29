# Porcelain Studio — RUNBOOK (any person or AI can follow this)

Free, open-source pipeline for 3D animated fables starring glazed-porcelain people.
No AI video. Every frame is rendered from code in Blender.

## Stack (all free)
- Blender 4.3 (GPL), Cycles + OpenImageDenoise
- MPFB 2.0.18 (MakeHuman for Blender, GPL) + "MakeHuman system assets" pack (CC0): rigged human characters
- Quaternius Universal Animation Library (CC0): 46 mocap-style motions, retargeted onto each character (`src/retarget.py`)
- FFmpeg + libass for assembly and captions; edge-tts (or any TTS) for narration
- GitHub Actions on a public repo as a free parallel render farm (`.github/workflows/render.yml`)

## Files
- `src/pstudio.py` — glazes (plain, patterned, image-textured, crackle that turns to gold kintsugi), set pieces, choreography helpers (`place`, `move`, `fr`, `glow`).
- `src/pstudio2.py` — `Person` (MPFB human glazed as porcelain, big head, enlarged eyes, painted iris, retargeted motions, jaw for talking and laughing), `village3()` (porcelain cobbles + painted 360° village backdrop + props), `shots()` (auto-aimed cameras: WS, MS, CU, LOW, OTS, with push-ins and depth of field).
- `src/retarget.py` — moves CC0 clips onto any MPFB rig (direction matching + twist).
- `src/ep3_golden_cracks.py` — a full 43.8 s episode as a script: cast, staging, performances, 23 shots.
- `assets/` — CC0 motion library, porcelain textures, painted backdrop.
- `episode/` — narration (TTS) and captions for the episode.

## Run locally
1. Install Blender 4.3. Install MPFB: `blender --command extension install-file -r user_default -e mpfb.zip`.
2. Unzip the system assets pack into `~/.config/blender/4.3/extensions/.user/user_default/mpfb/data`.
3. Key stills first (the quality gate): `STILLS=1,8.4,20,34 blender -b --python src/ep3_golden_cracks.py -- still out/`
4. Full render: `blender -b --python src/ep3_golden_cracks.py -- final frames/` (720x1280, 24 samples, denoise; renders every 2nd frame = animation on twos).
5. Assemble: frames at 12 fps → fps 24, lanczos upscale to 1080x1920, burn `episode/subs_v.ass`, mux `episode/audio.wav`.

## Render on GitHub (free)
Actions tab → render → Run workflow (script `ep3_golden_cracks.py`, mode `final`). 20 chunk jobs render in parallel (about 6 at a time), then `assemble` uploads the finished MP4 as the `video` artifact.

## New episode
Copy `ep3_golden_cracks.py`. Change the cast (`Person(...)`: outfit glaze, phenotype, hair, height), staging (`place`/`move`), performances (`strips`: which clip, when), jaw/laugh keys, the `plan` of shots, and the narration and captions.
House style: a new angle every 1.3 to 2 s, animation on twos, 2 to 4-word captions (white bold serif, cobalt outline, gold key word), narration only, no music.
