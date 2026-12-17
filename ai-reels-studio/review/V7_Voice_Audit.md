# V7 voice audit

The existing ElevenLabs Liam narration was reused. The generation script and shot timing record identify Liam, voice ID `TX3LPaxmHKxFdv7VOQHJ`, model `eleven_multilingual_v2`, stability 0.48, similarity 0.78, style 0.12, speed 1.04, and speaker boost enabled. These are recorded generation settings. The source is the existing mastered mix in `audio/episode_001_eleven_final_loudnorm.wav`, carried through the original V7 AAC stream. No synthesis, audition, credential access, or API request was needed.

The original V7 source correlation was 0.99984 with zero detected sample lag. The corrected proof stream-copies that AAC track. Decoded samples match the previous proof exactly. It fully decodes as five seconds of 48 kHz stereo AAC. Its inherited stereo delivery measurements are −15.64 LUFS and −1.50 dBTP. The two measured pauses are the source lead-in and the gap between narration phrases. No additional silence, peak change, or timing shift was introduced.

The approved captions describe context-based next-token estimates and a token joining the output. The output cue starts at 21.12s and continues to 23.067s in the source. The five-second proof preserves that timing and its 22.00s endpoint. The continuation is available in the approved episode. The chip still docks at 21.40s during the output phrase. There was no word retiming or phrase regeneration.

Pronunciation and conversational delivery require a listening review. Exact preservation of the encoded source and successful audio decoding establish fidelity, without independently assessing how Liam pronounces the technical terms. Human voice approval is pending.

