# SECURITY_REPORT.md — Security & Third-Party License Audit

## 1. Secret & Privacy Hygiene

- **Repository Visibility:** `PRIVATE` (`https://github.com/ShyamMohanvis/shyamdecode`).
- **Excluded Files:** `.env`, `.env.*`, `.dev.vars`, `private-ops/`, `retention_local.db`, `sheets_sync_preview.json`, `.agents/mcp_config.json` (removed local Windows user path), `node_modules/`, and large generated `.mp4`/`.wav` masters.
- **Automated Secret Scan:** Scanned all tracked text/code files for API keys (`sk-`, `ghp_`, `gho_`, `AIza`, `AKIA`, `ELEVENLABS_API_KEY`, `META_PAGE_ACCESS_TOKEN`, private keys).
  - **Result:** `0` real secrets found. (4 dummy test strings exist inside `ai-reels-studio/.agents/skills/caveman/packages/cli/tests/` as unit-test fixtures.)

---

## 2. Third-Party License Audit

| Component / Dependency | License | Commercial-Use / Attribution Notes |
| :--- | :--- | :--- |
| **`Tejashmakwana/motionmaxxing`** (`.agents/skills/motionmaxxing/`) | Apache-2.0 | `LICENSE` & `NOTICE` preserved under `.agents/skills/motionmaxxing/`. |
| **`yihui-dev/awesome-opus5-5-videos`** (indexed in `motion_intel.sqlite`) | MIT | Attribution & `source_url` preserved per row in `techniques` table. |
| **`joeseesun/opus-video-prompts`** (indexed in `motion_intel.sqlite`) | Author copyright retained | Author & `source_url` preserved; synthesized principles only. |
| **Remotion** (`ai-reels-studio/package.json`) | Remotion License (Source-Available) | **Commercial restriction:** Free for individuals & small teams (<=3 people); larger companies require a paid Remotion Company License. |
| **Motion Canvas** (`@motion-canvas/*`) | MIT | Free for commercial use. |
| **FFmpeg / Pillow / NumPy / Playwright** | LGPL/GPL (FFmpeg), HPND (Pillow), BSD (NumPy), Apache-2.0 (Playwright) | Standard open-source tooling. |
| **SFX Pack (`assets/sfx/shyam_decode_complete/`)** | Provenance tracked | See `USAGE_AND_PROVENANCE.txt` and `SFX_CATALOG.json` before commercial redistribution. |
| **Fonts (`DejaVu` / `Liberation`)** | Bitstream Vera / SIL OFL | Redistributable; Windows system fonts are not bundled. |
