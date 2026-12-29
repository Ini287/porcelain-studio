# Porcelain Studio — RUNBOOK (for any person or AI)

A free, open-source pipeline that makes 3D animated films of glazed-porcelain figurines.
Everything here is free: Blender 4.3 (GPL), CC0 animations (Quaternius Universal Animation Library), FFmpeg, edge-tts.

## What's in the kit
- `src/pstudio.py` — the toolkit: porcelain glaze materials (plain, patterned, image-textured, crackle-to-gold kintsugi),
  jointed porcelain figurine builder (`Character`), village set builder (`village()`), props, choreography helpers
  (`place`, `move`, `cuts`, `laugh`, `blinks`, `glow`, NLA `strips`).
- `src/ep_golden_cracks.py` — a full episode written as a script: staging, performances, 23 camera cuts.
- `assets/ual/` — CC0 mannequin skeleton + 46 motions (Idle, Idle_Talking, Walk, Walk_Formal, Interact, Sitting, Dance, Hit_*, Pistol_Aim (used as pointing), Spell (raised hand) ...).
- `assets/tex/` — porcelain textures (blue-white floral, azulejo tiles, cobbles).
- `assemble.sh` — frames + narration + captions → finished MP4.
- `colab/` — notebook + kit.zip to render on a free cloud GPU (Colab T4; Kaggle works the same way).

## Run it
1. Install Blender 4.3 (blender.org, free). No GPU needed (CPU works, slower).
2. `blender -b --python src/ep_golden_cracks.py -- preview /path/frames` (432x768, fast)
   - `final` = 720x1280; `gpu` = 1080x1920 with GPU + denoise; `still` = key frames only; optional `start end` frame range.
3. `./assemble.sh /path/frames out.mp4` (needs ffmpeg; narration audio + ASS captions come from the episode's audio folder).

## Make a new episode
Copy `ep_golden_cracks.py`. Change: characters (robe material, hair, beard, belly, height), `place/move` staging per shot,
`strips` (which motion when), mouth/blink keys, and the `plan` list of camera cuts (t0, t1, camera start, camera end, look-at, lens).
House style: a new camera angle every ~1.3–2 s, animate on twos (render every 2nd frame, play at 12 drawings/s), 2–4-word captions
(white bold serif, cobalt outline, key word gold), British narrator (edge-tts en-GB-RyanNeural, rate -4%).

## Speed (measured 2026-12-29)
- Hark server, 2 CPU cores, 432x768, 10 samples: ~8.9 s per drawing → ~1.8 h render per finished minute.
- Free cloud GPU (T4) expected 5–10x faster (not yet measured: Colab GPU quota was used up that day).
