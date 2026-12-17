# Episode 001 editorial proof QA

## Narration and timing

- Sunil Narnauliya performed the approved script in one ElevenLabs Multilingual v2 request. The narration is 48.576 seconds, mono 48 kHz PCM. The response reported 271 credits for 678 input characters. The balance immediately before generation was 30,711, giving an estimated 30,440 after this request in the absence of concurrent usage.
- The JSON includes the exact script text, provider word alignment, grouped phrase cues and emphasis suggestions. The provider-aligned text matches the submitted script exactly. Cue boundaries have not been independently hand-aligned by listening. The storyboard label “waveform-aligned” refers to timing returned with the generated take.
- FFmpeg decoded the full WAV and proof without errors. Narration measured −22.1 dBFS mean and −0.7 dBFS peak with no interval of 0.70 seconds or more below −45 dBFS. These checks cannot judge pronunciation, delivery or whether a pause feels right. I could not reliably listen to the generated take in this session. Sunil is the approved narrator and the connected take still needs listening review, especially “ChatGPT,” “Barish,” “context,” and “predict.”
- The proof uses the continuous narration excerpt at 23.50–33.50 with no music or effects. It starts on the pause before “Isi se,” with the question and partial reply already visible. The opening storyboard plans the visual question over the spoken premise, then lands the question again when Sunil asks it.

## Visual inspection

- The sole reference was the supplied 145.772-second Reel. I sampled it locally for its use of large foreground subjects, supporting annotations and changes in hierarchy between topics. The new artwork uses printed slips, large serif type, a monochrome cloud cutout and an annotated correction document. The proof moves from warm paper to dark ink at the spoken example, adapting the reference’s shift in subject and scale using original graphics.
- At 23.50–26.80, the question and what has been written are visible together. A bracket groups them before the blue next-token label appears. At 26.80, a hard palette and composition change introduces the rain reply. The paper then holds while its text appears with speech. The single “jab” piece travels to the empty position and settles at 33.10, with the result visible for the final 0.40 seconds.
- I inspected decoded frames 12, 72, 138, 225, 280 and 293 at 360×640. The question, partial answer, next-token label and docked piece read clearly in those samples. Captions stayed below the action, including during tile travel. Educational frames carry no channel marks. Branding appears in the storyboard’s separate proposed 2.40-second outro only.
- The shorter result hold limits how long a first-time viewer has to register the insertion. The still storyboard’s broader variety, warning cut and outro are proposals. The rendered proof covers two compositions, and the answer slot remains a symbolic illustration. Split-word examples are illustrative and do not claim to reproduce a particular tokenizer.
- The proof decodes to 300 frames at 720×1280, 30 FPS and 10.000 seconds with AAC narration. Visual inspection supports legibility in the sampled frames. Matching the reference’s energy and the take’s naturalness remain creative review decisions.

## Production gate

The approved ShyamDecoded_Episode001_FINAL.mp4 SHA-256 matched the recorded baseline 12d25931a58b7e58e7832e49db2c99597f153cd2703cd1bb2c59c3236223105b. This stage ends with the storyboard, narration and ten-second proof.
