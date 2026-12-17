# KNOWN_LIMITATIONS.md

1. **Motion Canvas Interactive UI:** `@motion-canvas/ui` is a browser-based interactive studio; on headless cloud environments (like Muse AI), use `editorial_v4/` (headless Chromium CDP) or `viral_motion_engine.py` (CPU Pillow).
2. **Linux Font Parity:** Windows proprietary fonts (`Segoe UI`, `Arial Black`, `Consolas`, `Georgia Italic`) are not bundled in the repo due to licensing. On Linux, `shared/fonts.py` automatically falls back to `DejaVu` / `Liberation` / `Inter` (installed via `fonts-dejavu-core fonts-liberation`).
3. **Excluded Large Media Fixtures:** `ai-reels-studio/audio/episode_001_eleven_final_loudnorm.wav` (13.18 MB) is excluded from git to avoid bloating the repository; `test_audio_partition_at_dock` in `test_episode_timeline.py` skips cleanly when that local WAV is absent.
4. **External APIs Excluded:** `ELEVENLABS_API_KEY`, Meta Graph API tokens, and YouTube OAuth tokens are excluded. Use pre-recorded WAVs or `edge-tts` for offline prototyping.
5. **Human Creative Gate:** Automated QA (`PASS`) never grants publishing approval; `human_creative_review` remains `PENDING_HUMAN_REVIEW`.
