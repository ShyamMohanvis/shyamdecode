# Shyam Decode — production QA & regression kit

Purpose: repair defects at their source, not endlessly patch flattened exports. This is a portable offline benchmark and agent workflow, not an installed patch for your existing private repository. Default thresholds are chosen house standards, not universal platform requirements or proven engagement targets. Agent review and actual evidence are required; this kit cannot independently authenticate screenshots, hear speech, run platform posting, or infer retention from motion. The actual EP018 upload is in Descript; its transcript and observed issues are bundled, but not the MP4. Actual EP011 sample benchmark reports are bundled (media not included).

## Start (Windows PowerShell or Linux/macOS)
Install Python 3.10+, FFmpeg/ffprobe on PATH, then `python -m pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v`. No subscription, API keys, or network calls required by the benchmark once dependencies installed.

In Antigravity copy the kit folder to your project (e.g. `qa/reel-quality/`), copy `.agent/skills/reel-quality-gate/` and `.agent/workflows/reel-qa.md` into the project's agent directory if appropriate for your installation, and paste `MASTER_PROMPT.md`. Adapt paths to your actual workspace; never replace an existing workflow or renderer blindly. Run from kit root or use explicit paths. The executable is `qa.py`.

```powershell
python qa.py audit --episode EP018 --video "D:/AI Reel/ep018/ep018_ai_workflow_voice_master.mp4" --out runs/baseline.json
python qa.py plan --report runs/baseline.json --out runs/repair_plan.json
# After source repair, actual caption export, and independently reviewed evidence:
python qa.py audit --episode EP018 --video candidate.mp4 --captions candidate.srt --review candidate_review.json --out runs/candidate.json
python qa.py compare --baseline runs/baseline.json --candidate runs/candidate.json --out runs/comparison.json
```
Use `--captions` only for exact displayed cues, not ASR transcript. Use `--review` for evidence-bound review file. Omit unknown inputs (they block release). `--preserve-audio` on compare enforces identical encoded audio stream hash if the source edit is supposed to preserve it. Exit 0 means operation succeeded (audit=PASS, compare=ACCEPT, plan generated), 2 means QA block/rejection, 3 means execution/data error. CI must treat nonzero as block. A candidate may resolve defects yet remain blocked; do not confuse partial improvement with release. A candidate already passing with no resolved checks is not certified improved by this comparator.

## Files
- `qa.py`, `policy.json`: executable checks and frozen defaults.
- `MASTER_PROMPT.md`, `.agent/`: integration and independent repair cycle.
- `REPAIR_PLAYBOOK.md`, `review_template.json`: evidence, captions, phone preview, audio, CTA and brand checks.
- `fixtures/EP018_*`: actual transcript and audit findings, no fabricated MP4 measurements.
- `benchmarks/`: real previous EP011 results and reproducible comparison; unverified evidence remains unknown.
- `audience_protocol.md`: retention experiment design, separate from release QA.
- `tests/`: regression tests, including synthetic fixtures. See TEST_RESULTS.md for run results.

No tool can automatically prove perfection. Pixel-change metrics are diagnostics; more motion does not automatically mean a better video. Review items require reviewer attestations, not automatic passes. No editing, uploading or publishing is done by qa.py; your agent fixes actual source with the existing renderer. Baseline and candidate must use identical policy and episode. For a new policy version rerun both, never change it just to get a pass.

Additional files: `scene_contract_template.json` specifies planned proof, narration timing, meaningful state changes and CTA tests. `audience.py` and `audience_template.json` compute descriptive normalized outcomes from real, matched Insights exports. `PASS_NO_PROVEN_IMPROVEMENT` means a candidate meets the release policy but no previously failed gate was demonstrably resolved; approval to distribute remains a separate human decision. `PARTIAL_VERIFICATION_NOT_RELEASED` means missing information was supplied, but no previously failed gate has been demonstrated fixed and release is still blocked.

## V2: final release verification (required, not optional)
The ordinary `compare` command is diagnostic: a saved report could be fabricated or stale. V2 requires the full canonical check set, current schema/engine/policy hashes, valid core metrics, and caption/review input hashes. Same-byte video changes are only verification, not a video improvement. The release verifier **freshly audits both files** and rejects changed baseline reports, source video, policy or engine. Store the four trusted hashes outside the repair agent's writable workspace; pin them in CI or retain with a human reviewer **before** making changes. Do not recalculate pins to make a candidate pass. Keep the baseline video, exact captions, review, referenced evidence and report immutable. This is an integrity workflow, not cryptographic authentication of claims or protection against a malicious agent that controls the executable or trusted pins.

1. Run baseline `audit` with actual baseline inputs; freeze its report and assets. Copy `release_manifest_template.json` to a working manifest, using actual paths relative to that manifest (absolute paths also work). Null denotes missing inputs. Keep the baseline input paths consistent with its original audit.
2. In PowerShell, collect the four pins **before repair**, store the values separately under reviewer control:

```powershell
$policyPin = (Get-FileHash policy.json -Algorithm SHA256).Hash.ToLower()
$enginePin = (Get-FileHash qa.py -Algorithm SHA256).Hash.ToLower()
$baselinePin = (Get-FileHash baseline.mp4 -Algorithm SHA256).Hash.ToLower()
$reportPin = (Get-FileHash runs/baseline.json -Algorithm SHA256).Hash.ToLower()
```

3. After independent candidate review and successful test suite, run (with the trusted pins loaded, not recomputed):

```powershell
python qa.py release --manifest release_manifest.json --expected-policy-sha256 $policyPin --expected-engine-sha256 $enginePin --expected-baseline-sha256 $baselinePin --expected-baseline-report-sha256 $reportPin --out runs/release.json
if ($LASTEXITCODE -ne 0) { throw 'Release blocked: inspect report or tool error' }
```

Add `--preserve-audio` if exact encoded stream identity is required. Only exit 0, `verification: FRESH_FILE_AUDIT` and `decision: ACCEPT` permit the improvement workflow's release approval; external publishing still requires explicit user authorization. Fresh baseline measurements must match the frozen report; if tools/inputs changed, investigate and re-establish a baseline under reviewer control, not silently. Existing V1 reports must be re-audited with V2. For clean new productions with no failed baseline, a PASS audit can be used as a separate human review decision; it is not proven improvement. Never use a stale report as authorization to publish a different file.

Audience V2 requires distinct variant IDs, platform media IDs and video hashes, a common experiment ID, source hashes and valid counts. It rejects duplicate variants and impossible unique DM counts. Source hashes are provenance attestations, not verification of the underlying Insights export. The descriptive result is not causal evidence; no paid dependency was added. Audience CLI exits 0 only for `DESCRIPTIVE_IMPROVEMENT`, 2 for incomplete/no improvement, 3 for data errors.
