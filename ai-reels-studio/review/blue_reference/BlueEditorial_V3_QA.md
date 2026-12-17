# Blue Editorial V3 QA

## Visual review at 360px

I inspected decoded V2 frames before editing. At F031 (1.033s), the prompt text has disappeared while its panel is still visible. At F033 (1.100s), the AI tile appears below the empty prompt without a connection. At F036 (1.200s), the alternatives crowd the moving AI tile. The sequence makes the appearance of the candidates look independent of the prompt.

V3 preserves the prompt text as the panel condenses and relabels the same object as model context at F037. A short connector leads directly from that panel to the emerging AI tile. The two alternatives appear once there is room beside the tile, and model context recedes as selection finishes. At F044 the prompt text, context label, connector and candidate group are readable in the same frame. At F113 the same AI tile is docked in the reply. Frames F113–149 provide the existing 37-frame result hold.

The frame comparison shows a clearer muted explanation because the viewer can see what the candidates came from. The alternatives still rely partly on their grouping beside AI. A viewer test is pending. The educational frames are free of branding.

## Technical and voice review

Only the transition layers in F026–089 were edited. The original selected tile artwork and pose sequence resume by F044. The V2 docking frames from F090 onward were carried over, as were the caption layers and result hold. The full video was re-encoded, so those frames have small compression differences. Both videos fully decoded at 360px for review. V3 is 150 frames and 5.000 seconds, with 48kHz stereo AAC.

The original ElevenLabs Liam stream was copied. Both decoded audio tracks match sample for sample across the full five seconds, so timing, pauses and emphasis are preserved. Human listening for pronunciation and intelligibility remains pending. No match to the reference speaker’s delivery was assessed.

Quarter-second sample targets use the closest 30 FPS frame, with half-frame ties rounded up. The sheet also includes F149. The approved 48-second master SHA-256 remained unchanged. Creative approval is pending.
