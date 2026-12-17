# Owner-supplied narration

Generate the narration outside the studio with the approved voice and exact approved script. Keep the original provider file and export a PCM WAV. Supply timing JSON with the provider character alignment and a request record containing the text, voice_id, model_id and voice_settings.

Run from the studio root.

    python tools/import_narration.py EPISODE_FOLDER LISTENING.wav ORIGINAL.mp3 TIMING.json

The command stages a versioned package and records the hashes of the audio, timing and script. It preserves the original provider bytes and leaves the episode manifest and approvals untouched. The owner reviews the WAV against the script and confirms voice provenance before setting the episode narration path to the imported listening.wav and recording voice approval through the existing manifest review process. Use the imported timing.json with the existing editorial align stage to produce a draft for caption review.

Project-managed calls allow metadata reads at the models, subscription and voice endpoints with redirects disabled. Paid synthesis stays closed. Credentials available to the same Windows account remain accessible to that account. An independently controlled executor would require a separate OS identity or external service that owns the credential and enforces authorization, output and usage limits.
