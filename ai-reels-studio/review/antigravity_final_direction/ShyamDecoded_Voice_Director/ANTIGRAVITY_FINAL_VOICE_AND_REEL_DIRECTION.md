# SHYAM.DECODED — FINAL VOICE DIRECTOR + EPISODE 001 QUALITY RESET

## Decision from the three supplied auditions

**Provisional voice: C1 Liam** (`TX3LPaxmHKxFdv7VOQHJ`). It is the closest positioning to a modern, energetic creator explaining technology. **Do not treat this as an approved permanent voice**: the voice metadata in `voices.json` describes Liam, Brian and Chris as English/American-accented premade voices, not native Hinglish speakers. Their 9–11-second samples cannot establish that they will pronounce an entire 48-second Hinglish script reliably.

- **C1 Liam:** youthful social-media energy; 9.938-second sample. Start here as the current baseline.
- **C2 Brian:** resonant, comfortable but more formal/slower; 10.635-second sample; not first choice for rapid tech reels.
- **C3 Chris:** casual/conversational; 9.149-second sample. Backup if C1 is too performative or Hindi sounds less clear.

Identical trial: `eleven_multilingual_v2`, stability 0.48, similarity 0.78, style 0.12, speed 1.04, speaker boost enabled. **These are audition conditions, not proof of perfect settings.**

### Critical voice decision gate

1. Keep C1 Liam as the temporary creative baseline.
2. Check ElevenLabs accessible voices for a Hindi-verified Indian English / bilingual Hindi voice. Do this via the existing local API credentials and documented voice enumeration endpoint; do not guess voice IDs.
3. If a genuinely accessible Hindi-verified candidate exists, generate one **8–12 second** matched audition with the **same script** as Liam, then compare at equal loudness. This is the only new audition needed; conserve free credits.
4. Prefer the Hindi-verified voice if it sounds more natural without sacrificing energy and clarity. If it is worse, retain Liam for the draft but flag the Hindi pronunciation limitation explicitly.
5. **Do not silently select an untested voice**; output the comparison and mark `voice_status: provisional` until an actual person approves the recorded audition.

## Correct the educational script before synthesizing audio

The earlier line “AI chhote-chhote tokens predict karta hai” is imprecise. **The input is processed as tokens, then the system generates output tokens successively.** Do not imply that an entire answer is known in advance or that every next token is always selected by highest probability.

### Suggested narration for the episode (Hinglish, approximately 45–48 seconds, timing must follow the approved actual audio)

**0–4s — Hook**  
“ChatGPT poora jawab ek saath nahin likhta. Phir itni jaldi reply kaise?”

**4–10s — User question**  
“Tum sawaal bhejte ho. Pehle us text ko chhote pieces, yaani tokens, mein process kiya jaata hai.”

**10–17s — Explanation**  
“Token kabhi poora word hota hai, kabhi word ka ek hissa. Ye example sirf samjhane ke liye hai.”

**17–27s — Next token**  
“Phir model context dekh kar agle token ke options estimate karta hai. Ek token output mein judta hai.”

**27–35s — Repeat**  
“Uske baad wahi process repeat hota hai. Token by token, tumhara reply banta jaata hai.”

**35–42s — Reality check**  
“Lekin fluent answer hamesha sahi nahin hota. Important facts ko verify karo.”

**42–48s — Payoff**  
“Bas itna samjho: prompt, tokens, prediction, reply—aur verification. Shyam.Decoded.”

This is an **editorial draft**, not a locked 48-second voiceover. Record/synthesize with the chosen voice first, then adjust wording and shot boundaries to measured duration, natural breathing and meaning. Do not time-stretch speech to a rigid plan without QA.

### Targeted pronunciation audit sentence

“ChatGPT ko sawaal do. Woh tokens ke context se next token generate karta hai. Prediction ka matlab guarantee nahin. Isliye answer verify karo.”

Pronunciation checks: **ChatGPT**, **sawaal**, **chhote**, **tokens**, **context**, **prediction**, **generate**, **verify**, **Shyam.Decoded**. Make the brand spoken as **“Shyam Decoded”**; the on-screen handle remains exactly **@shyamdecoded**.

For English-first premade voices, test both sensible Romanized Hindi and selected Devanagari phrases; choose whichever is understandable to a native Hinglish reviewer. Do not apply global spelling hacks to a whole script without listening. Avoid emoji and unpronounceable UI labels in narration strings.

## ElevenLabs API + key safety

- Load `ELEVENLABS_API_KEY` from a locally gitignored `.env` or secure environment variable. Never commit, log, upload or print it.
- Before spending credits, query account-available voices and models; use only supported combinations and available quota. No invented voice IDs.
- Keep `eleven_multilingual_v2` as the safe initial model because this trial already used it and it supports Hindi. Consider newer expressive models only after checking exact API compatibility and budget.
- Initial trial values: stability 0.48, similarity_boost 0.78, style 0.12, speed 1.04, use_speaker_boost true (only where supported).
- For pronunciation retries: change **text** first, then one model/setting at a time. Do not regenerate 48 seconds repeatedly.
- Cache each audio segment by SHA-256 of text + voice ID + model ID + settings; store raw WAV/MP3 and timing metadata. No secret in cache keys or output manifest.
- Confirm the account's commercial-use rights before monetized public release. Free plan cannot be assumed commercially licensed.

## Professional performance standard

The voice must sound **like a curious Indian technology educator speaking to one person**, not a theatrical announcer. Target natural energy in the opening, clarity for the conceptual middle, and slightly slower emphasis during the verification warning.

Reject a clip if it has any of: unintelligible Hindi, aggressive US accent on basic Hindi, phoneme substitutions that change meaning, robotic beat-by-beat delivery, artificial pitch/volume changes, audible join clicks, exaggerated “YouTuber shouting”, phrases that rush ahead of the animation, long dead-air gaps, or final syllables clipped by the timeline.

The reference auditions have approximate durations C1 9.938s, C2 10.635s, C3 9.149s. Faster is not necessarily better. Re-listen at matched loudness rather than choosing by duration or RMS.

## Image/animation direction — use existing project

Project: `D:\AI Reel\ai-reels-studio`.

- **No human characters** and no pre-made footage. Render explanatory graphics procedurally.
- Keep the hero object large on a phone: question → token chips → model metaphor → candidate selection → selected token physically docking → reply → verification.
- The same example question, tokens, candidate alternatives and final answer must remain semantically connected. Avoid disconnected random words in demo.
- The visual must teach even when playback is muted. No screen should depend solely on subtitles to explain what the main object is doing.
- Use a deterministic 2.5D camera, negative space only when purposeful, restrained SFX; avoid slideshow cards, gratuitous glow and endless spinning rings.
- First second: immediate intelligible surprise. No long logo introduction.
- Ending: meaningful educational takeaway before the brand payoff.

## Persistent branding

- Show the compact **SHYAM.DECODED** wordmark or **@shyamdecoded** continuously throughout the educational portion.
- Default approximately x=72, y=210 on the 1080×1920 composition; validate against UI overlays for each major platform rather than assume one universal safe area.
- Keep the mark readable, not flashy, and move/dim only with deterministic collision avoidance. Avoid overlapping captions, charts, the central token hero, or platform UI.
- During the last ~2.5 seconds, transition the recap tokens into the large animated **SHYAM.DECODED** wordmark, tagline **AI & TECH, DECODED.**, and clear **@shyamdecoded**. Stop displaying a duplicate small watermark once the large end-card starts.
- End-card name and handle must be readable at **360px video width** with no subtitle overlap, and the final fully formed lockup should hold at least 0.65s.

## Minimal recursive execution contract (do work, not only plan)

**Phase A — Audit.** Inspect current episode, three supplied auditions, voice metadata, source renderer, audio timeline and frame contact sheet. Produce a timestamped defect list. Identify if actual project files differ from prompt's expectations.

**Phase B — Voice choice.** Use the matched same-script comparison. Keep C1 provisional unless a stronger accessible Hindi-native candidate audibly wins. Store `config/voice.json` with approved voice ID, model, settings, language, pronunciation notes, cache hash and approval status. Never invent an account permission or approval.

**Phase C — Audio first.** Lock accurate script, synthesize in natural phrase-length chunks, reassemble with tiny crossfades only if needed, preserve natural gaps, and normalize to approximately -16 LUFS integrated / <= -1 dBTP after mastering. Test intelligibility on phone speaker and headphones. Avoid loud music; SFX should not mask consonants.

**Phase D — Synchronize.** Use reliable alignment or timed word/phrase cues from the final audio. Animate visual causality at spoken keywords. Don't use rough per-word estimates without inspection.

**Phase E — Prove visuals.** Export three short proofs: (1) 0–7s hook, (2) 19–27s token selection, (3) last ~3 seconds branding. Generate muted 360×640 clips and quarter-second contact sheets; inspect at least every 0.1s around collisions and logo glyph formation. Record before/after frames.

**Phase F — Full episode.** Only after the proof gates, encode **one** 1080×1920, 30 FPS H.264/AAC captioned 48s publication MP4 (or exact approved new duration if the revised narration changes it). Do not generate clean/social duplicates as additional publication masters. Keep intermediate proof files internal.

**Phase G — Real QA.** Check exact frame count, timestamps, no blank/flash frames, continuous brand logo, caption readability, narration/caption accuracy, SFX balance, clipping, end-card hold, no text cutoffs, full FFmpeg decode. Separate `technical_pass` from `artistic_human_approval` and `voice_human_approval` in report. If approval isn't obtained, mark `PENDING`, not `PASS`.

Deliver **one publication video**, **one cover**, **one report**; keep source and previews in the project. Final names: `ShyamDecoded_Episode001_FINAL.mp4`, `ShyamDecoded_Episode001_Cover.png`, `ShyamDecoded_Episode001_QA.md`.

## Key correction that matters more than another render

Do not falsely label an American English premade as a natural Indian Hinglish voice. Choose the best available voice from an actual equal-script audition; prefer regional pronunciation accuracy over energy when both cannot be achieved. Likewise, don't call a video “viral” or a voice “perfect” just because tests pass.
