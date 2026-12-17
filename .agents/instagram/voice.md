# voice.md — Channel Voice & Documentary Identity

Channel configuration derived from `CHANNEL_RULEBOOK.md` (Version 1.0).
Fill in any `{{placeholder}}` fields with your real channel details. Never invent
metrics, historical claims, or citations.

---

## Channel Identity

- **Channel Name:** भारतीय ज्ञान परंपरा · दर्शन संवाद (`studio/weekly.config.json`)
- **Instagram Handle:** {{@your_handle}}
- **Format:** YouTube Shorts + Instagram Reels (9:16, 1080x1920, 30 FPS — `30–45s` standalone per `CHANNEL_RULEBOOK.md`, `55–80s` 6-beat storytelling in Weekly Studio)
- **One-sentence positioning:** Evidence-based Hindi spiritual and historical documentary Shorts exploring Bhagavad Gita, Upanishads, Ramayana, Mahabharata, and ancient Indian heritage.
- **Audience:** Curious Hindi-speaking viewers who want primary-source clarity and cinematic depth rather than generic motivational quote reels or unverified WhatsApp-style claims.
- **Five Content Pillars (`CHANNEL_RULEBOOK.md` §11):**
  1. Bhagavad Gita and its teachings
  2. Indian scriptures and philosophy (Upanishads, Vedanta, classical traditions)
  3. Ancient Indian history and heritage (epigraphy, temples, archaeological sites)
  4. Myth versus fact (popular stories checked against critical editions & primary texts)
  5. Stories and lessons from Indian spiritual traditions

## Voice & Narration Rules (`CHANNEL_RULEBOOK.md` §6)

- **Primary language:** Natural spoken Hindi in Devanagari script; canonical Sanskrit verses kept strictly accurate and verified against primary sources.
- **Narrator persona:** Mature Indian male Hindi voice — deep, composed, clear diction, controlled emotional emphasis, natural pauses, documentary authority.
- **Voice generation policy (`studio/weekly.config.json`):** Kokoro (`hm_omega`) is disabled as weekly studio default (`use_kokoro_default: false`) and preserved only for existing standalone scenes (`src/gita30/`). Weekly production evaluates open-source male Hindi candidates (`IndicTiny indic_tiny_hindi`, `Piper hi_IN-rohan-medium`, `Indic Parler-TTS Rohit`) at `~0.92` speed and blocks batch synthesis until `voice.approved: true`.
- **Verification:** Audio pronunciation and timing verified via WhisperX forced alignment (`scripts/align_and_qa_hindi.py` / `scripts/weekly/audio_master.py`).
- **Measured pace (`beats.py --wpm`):**
  - Pure Hindi speech rate: **~135–145 WPM** (default `--wpm 140`) with Sanskrit/tatsama compound weighting.
  - With documentary clause & scene pauses (default `--beat-pause 0.60`, `--lead-in 0.35`, `--tail-out 1.15`): effective overall pace is **~115–125 WPM** across a 30–45s Reel.
- **Words & phrasing I actually use:** सरल भाव, मूल पाठ, अध्याय, श्लोक, प्रमाण, अभिलेख, सजगता, कर्तव्य, इतिहास, परंपरा, सूक्ष्म अंतर।
- **Words & patterns I NEVER say:**
  - Greetings or channel intros (`नमस्ते दोस्तों`, `स्वागत है`, `आज की इस वीडियो में`).
  - Scroll-begging or engagement bait (`स्क्रॉल मत करो`, `वीडियो को अंत तक देखें`, `फॉलो करो`, `कमेंट में जय लिखें`).
  - Unnecessary English buzzwords or translated AI clichés (`आज के तेज़-तर्रार जीवन में`, `आइए गहराई से समझते हैं`, `मील का पत्थर`, `यह सिर्फ़ X नहीं बल्कि Y भी है`).
  - Unverified superlatives (`चमत्कार जिसे विज्ञान मानता है`, `100% प्रमाणित`).
- **Face / visual style:** Faceless Motion Canvas 2D documentary animation (`src/gita30/` charcoal/gold/parchment per `CHANNEL_RULEBOOK.md`, and `src/weekly/` illustrated 2D Indian storybook midnight-blue `#071020`, antique gold `#D4AF5A`, warm amber `#D97B29`), subtle tanpura/flute ambience (`-16 LUFS`, `<= -1 dBTP`).

## Editorial Positions (`CHANNEL_RULEBOOK.md` §9)

1. Separate original scripture (critical editions, primary texts) from later folklore or commentary.
2. Distinguish archaeological/historical evidence from religious tradition — never blur the two.
3. Acknowledge scholarly disagreement or commentary variations plainly (e.g., `"भाष्यों में सूक्ष्म अंतर हैं"`).
4. Never fabricate a shloka, date, quotation, or audience metric. If a claim cannot be verified, exclude it or label uncertainty explicitly.

## Off Limits

- **No invented quotations or Sanskrit verses.**
- **No unverified scientific-proof claims** for philosophical or mythological narratives.
- **No AI-generated reconstructions labeled as authentic historical photos or archaeological evidence.**
- **No copyrighted Bollywood/bhajan audio without license.**
- **No automated Instagram posting, commenting, following, or mass DMs.**
- **No unrelated engagement bait** at the end of a Reel (`CHANNEL_RULEBOOK.md` §5).

## Approved Proof & Sources Workflow

- Primary Gita JSON-LD: `scripts/research_fetch.py --iitk <chapter.verse>` (`heritage.iitk.ac.in`)
- Scholarly / ASI / Museum / University sources: `scripts/research_fetch.py --url <url> --pillar <1..5>`
- Citations logged in `assets/research/<episode>/citations_manifest.json` and referenced in the caption/description.

## The Ask (Respectful & Non-Manipulative)

- **Default Reel ending (`35–45s` Takeaway):** Memorable closing insight + primary source/verse reference on screen (plus an optional single thoughtful reflection prompt or save prompt in the caption, never cheap comment-farming).
- **Hashtag budget:** Up to **5** specific topic hashtags per Instagram post (no `#viral`, `#fyp`, `#whatsappstatus`, `#sanatanstatus`).
