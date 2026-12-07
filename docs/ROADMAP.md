# Build roadmap

## Stage 1 — Script and storyboard workspace
- Script input (Hindi / English)
- Character bible with repeatable appearance descriptions
- Scene and shot breakdown
- Prompt drafts and JSON export

## Stage 2 — Visual consistency
- Character reference image upload
- Per-character visual locks (face, hair, costume, age range, palette)
- Shot-level framing, expression, pose, background and continuity notes
- Optional image-generation adapter, selected only after checking its current license, access and hardware requirements

## Stage 3 — Motion and dialogue
- Evaluate image-to-video / animation backends suitable for 2D Indian serial or anime aesthetics
- Dialogue and narration tracks kept separate
- Lip-sync and shot timing
- Test on a short 10–20 second sample before scaling

## Stage 4 — Episode assembly
- FFmpeg-based shot, voice and music assembly
- Captions and export presets (9:16 and 16:9)
- Continuity and missing-asset checks

## Design constraints
- Keep recurring characters visually consistent across scenes.
- Separate narrator voice from character dialogue.
- Do not assume free GPU capacity. Confirm availability, license, limits and output rights before integrating a provider.
- Prefer a small, testable pilot before attempting a 10–15 minute episode.
