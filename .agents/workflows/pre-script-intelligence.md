---
description: Run mandatory pre-script retention intelligence before generating any Shyam Decode script
---
1. Run `python retention_studio/pre_script_brief.py --episode EPXXX --topic "<TOPIC>" --format <tutorial|reveal|showcase> --out <BRIEF_JSON>`.
2. Review `data_status` (`AUDIENCE_BACKED` vs `PROVISIONAL_NO_AUDIENCE_DATA`), `repeat_rules`, `avoid_defects`, and `test_hypothesis`.
3. Run `python retention_studio/script_engine.py --brief-id <BRIEF_ID> --out <SCRIPT_REPORT_JSON>` to generate and challenge 3 candidates (A, B, C) under the 100-point editorial rubric.
4. Lock approved narration before voiceover and storyboard generation.
