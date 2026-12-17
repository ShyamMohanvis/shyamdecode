# Animated history documentary setup guide

1. Create a project folder with a research note, a script, an evidence folder and a render folder. For a Lindisfarne episode, start with the Anglo-Saxon Chronicle excerpt and a documented date. Separate recorded events, quoted accounts and artistic reconstruction. [English Heritage source extract](https://www.english-heritage.org.uk/visit/places/lindisfarne-priory/history/sources/)
2. Open the project in Claude Code and check your account access and local tool availability. Use the official setup for your operating system. Review any proposed package installs before running them. [Claude plans and pricing](https://claude.com/pricing) · [Claude Code access](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
3. Create the approved narration as one connected take. Kokoro is one option for local text-to-speech. Check its model card and voice list, try a 15-second extract, and listen to dates and place names before rendering a longer take. [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M)
4. Generate original illustrations or use footage you have permission to reuse. Check the selected model and account terms before sending generation requests. Keep shot numbering and evidence provenance in one file. [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing)
5. Build a scene list against the finished narration, including scene start, visual action and caption. Render a short proof first. Confirm title and subtitle size on a phone, then check every edit in the full decoded export.
6. Keep the script, raw takes, images, licenses, timings and QA notes beside the delivered file.

## Planning prompt

> Read my source notes and exact script. Produce a shot list with the spoken phrase, start time, primary subject, visual action and source for each shot. Keep the script unchanged. Mark claims that need sourcing and clearly label artistic reconstruction. Suggest a 10-second code-generated test that includes one location reveal and one meaningful transformation. Report any dependency or account costs before using a paid service.

## Illustration prompt

> Create an original widescreen illustrated scene of a Northumbrian coast in AD 793, with a longship offshore and a readable coastline. Use an ink-and-parchment palette. Leave room around the edges for a camera move. Maintain the ship, coast and light direction across related shots. Treat ominous imagery described by the chronicle as illustration.

## Render prompt

> Use the approved narration and checked phrase timings. Generate original graphic overlays with the project's Python and FFmpeg pipeline. Keep people from the reference presenter out of the cut. Use only authorized evidence footage. Render a new review version and inspect caption shaping, scene joins, audio peaks and mobile readability.

