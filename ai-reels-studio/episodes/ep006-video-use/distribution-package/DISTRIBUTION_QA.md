# Episode 6 Distribution QA Sign-Off — Production Reel Locked
- **Episode**: `ep006-video-use`
- **Topic**: Video Use: Turn 2-Hour Streams into 32 Vertical Clips in 20 Mins
- **Target Platforms**: YouTube Shorts, Instagram Reels, Facebook Reels
- **Official Handle**: `@shyam.decode`
- **Channel**: Shyam Decode

---

### 1. Locked Production Master Media
- **Master Video**: `pacing-review-v1/EP006_Hinglish_Faster.mp4` (720×1280 9:16 vertical, 30.0 FPS, 50.233s)
- **Video SHA-256**: `8b21a588638958e30253766df6f4b4829127ec8ec69e1da52ef52c3eca488616`
- **Script SHA-256**: `298e9d5aae5a6e80c24f742dcdb2aa7d132db7a2b2a9fc3f31b04363ac65af17` (100% verbatim Hinglish match)
- **Audio Profile**: Integrated loudness `−19.95 LUFS`, `2.50 LU LRA`, True Peak `−2.30 dBTP`
- **Resource Guide**: `Video_Use_Setup_Guide_v1.pdf` (SHA-256: `d09ec25f70912bdfec6c52388e7da3513b29f968d024c17698231fd596114d0b`)
- **Editorial Covers**: `cover-1.png` (Stack design, 1080×1920) & `cover-2.png` (Steps design, 1080×1920)

---

### 2. Multi-Platform QA Audit
| Gate | Status | Verification Summary |
| :--- | :--- | :--- |
| **Media Gate** | **PASSED** | 50.23s cut locked as publication master with 9:16 aspect ratio |
| **Script Gate** | **PASSED** | Verbatim narration synchronized to the locked script |
| **Audio Gate** | **PASSED** | High speech intelligibility at −19.95 LUFS, well within platform tolerance |
| **Safe Areas** | **PASSED** | 360px phone safe zone verified for Nirmala UI captions & terminal evidence |
| **Claims & URLs**| **PASSED** | Primary sources verified for browser-use/video-use, whisperX, and Claude Code |
| **Dry Run** | **PASSED** | State `QA_READY` with **0 blockers** across all 3 platforms |
