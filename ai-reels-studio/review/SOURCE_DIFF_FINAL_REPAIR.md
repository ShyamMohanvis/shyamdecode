# Final repair source diff summary

- `src/overhaul/safe_layout.py`: added shared design-coordinate brand, caption,
  platform UI and minimum-gap layout definitions.
- `src/overhaul/brand.py`: changed persistent brand slot to the fixed reserved
  upper-left region and added a restrained navy pill; entrance remains limited.
- `src/overhaul/render.py`: removed independent/duplicated positioning and
  composites exactly one persistent mark per educational frame.
- `src/overhaul/scenes.py`: reflowed upper labels so reserved brand region is
  not crossed, and retained the existing 17-27-second choreography.
- `src/overhaul/safe_layout_audit.py`: checks 1,440 frame times plus captions,
  scene labels and platform zones for minimum 24 px spacing.
- `src/overhaul/render.py`: AAC target raised to 192 kbps.
- Existing Liam audio retained. `audio/episode_001_eleven_final_loudnorm.wav`
  contains the two-pass normalized mix.
