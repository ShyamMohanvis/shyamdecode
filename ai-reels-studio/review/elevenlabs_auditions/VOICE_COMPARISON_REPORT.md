# ElevenLabs Voice Audition Comparison

## Shared audition text

ChatGPT se sawaal poochte hi AI chhote-chhote tokens predict karta hai. Har
token ke baad woh agla option choose karta hai, aur dheere-dheere poora jawab
tayyar hota hai.

## Baseline settings

- Model: `eleven_multilingual_v2`
- Stability: `0.48`
- Similarity: `0.78`
- Style: `0.12`
- Speed: `1.04`
- Speaker boost: enabled

## Accessible candidates

| Candidate | Voice | Profile | Clip | Duration |
|---|---|---|---|---|
| C1 | Liam | Young, energetic, social-media creator | `C1_Liam.mp3` | 9.938 s |
| C2 | Brian | Deep, middle-aged, resonant, classy | `C2_Brian.mp3` | 10.635 s |
| C3 | Chris | Young/middle-aged, casual, conversational | `C3_Chris.mp3` | 9.149 s |

All three clips passed full MP3 decode. The same text and baseline settings
were used for every candidate. Liam was used as a pragmatic provisional
episode voice because no human selection response was available. Actual
human listening and pronunciation review are still required before it can be
marked as approved.

The ElevenLabs API key is stored locally in the gitignored `.env` file and was
not included in this report or the audition files.
