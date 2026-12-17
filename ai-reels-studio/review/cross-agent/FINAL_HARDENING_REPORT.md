# Current production readiness

Offline readiness PASS. Existing audio rendering PASS in offline regression scope. Authorized provider synthesis BLOCKED. Source recovery PASS from the prior verified backup. Independent media recovery NOT_VERIFIED. Cross-agent activation BLOCKED. Agent-native enforcement NOT_VERIFIED.

The eight known submission routes either deny at the shared boundary or return preserved cached audio. The direct voice listing script now uses the shared metadata allowlist. Redirects are rejected. Independent authorization and authorized paid execution tests remain BLOCKED. Manual narration staging and negative endpoint fixtures passed. The same OS account can still access credentials or issue requests outside these project-managed routes.

Two matching runs of python tools/verify_cross_agent.py passed. The scoped source fingerprint is 01d112af25cebdc303b07357164be6d591a891f2183944874d62779fa535aca9. All 421 media hashes matched. The conservative recovery shortlist has 58 files and 205,358,568 bytes before filesystem overhead. Approval and licensing evidence is incomplete, so the shortlist preserves master candidates as a precaution. No separate recovery destination was verified.

Model usage remains 0/63. The remaining prerequisites are verifiable included-only access for Codex and Antigravity, first-party sign-in plus included-only confirmation for Claude, and an independently controlled destination for the shortlisted media. See MANUAL_NARRATION_IMPORT.md for the local workflow.

# Historical reports

The following sections document earlier states. The current-state section above supersedes their authorization and regression results.

# Cross-agent hardening status: PARTIAL

## Recovery

BACKUP_CORE PASS. 5,153 entries and 303,657,127 bytes were checked. Hashes were normalized to lowercase before comparison and validated as 64 hexadecimal characters. There were no corrupt backup files, invalid hashes, unreadable files, or source mismatches. All 5,153 backup paths were accounted for. Twenty-one representative files restored outside the project with matching hashes. One later-generated audit baseline file was separately backed up and restored. See RECOVERY_REPORT.md and SUPPLEMENTAL_BASELINE.json.

## Integration

CLAUDE.md now imports AGENTS.md and retains its original project-specific content. A deterministic sync tool copies the complete seven canonical Shyam skill folders, including resources, to .claude/skills. Apply and check both reported 7/7. A disposable drift fixture was detected. Existing six unrelated Claude skills were preserved.

## Runtime discovery

Antigravity, Codex and Claude command-line runtimes are installed. Prior Antigravity catalog evidence lists all seven Shyam skill descriptions. Exact physical path/body loading, manual invocation, automatic activation and negative controls remain NOT_VERIFIED. App/IDE evidence and Claude context diagnostics were not collected.

## Regressions

After removing six unused imports/variables, ESLint passed. Python suite passed 54 tests, TypeScript passed, motion preflight passed for three scenes, and Claude skill sync passed. The final full regression was run once after edits. Two completed final runs are not claimed.

## Verdict

PARTIAL. Recovery and static project integration pass. End-to-end runtime skill activation and enforced external-action security checks remain unverified.


## Recovery accounting correction

The initial FAIL came from comparing inconsistent inventory scopes: generated audit evidence was excluded from expected paths although BASELINE.json was present in the backup payload. The backup metadata manifest was also created after the payload inventory. Recheck confirmed 5,153 payload entries, 303,657,127 bytes, zero missing or unexpected payload files under the corrected scope, zero hash issues, and 21/21 restored samples. Historical mismatch is retained here as audit history. Production media extensions remain excluded and require separate recoverability review.

## Implementation follow-up

The offline verifier completed two consistent passes. It checks the import, all 86 skill lock records, seven Claude packages, compatibility inventory, security fixtures and repository regression commands. Audio and video fingerprinting covered 421 studio files and searched for identical files under the parent workspace. No identical second copy was found in that scope.

Eight ElevenLabs submission paths share the exact-request gate. Three offline tests exercise denial, redaction, missing configuration, candidate changes and legacy protected output with a mocked provider. The distribution entry point builds dry-run packages. The request allowlist is an operator-controlled environment setting and its trust boundary ends at the host process environment. See SECURITY_GATE_TESTS.json and REMAINING_BLOCKERS.md.

Source recovery PASS. Media recovery NOT_VERIFIED. Static synchronization PASS. Runtime activation NOT_VERIFIED. Project-level security is PASS for the tested paths and NOT_VERIFIED beyond them. Agent-native security NOT_VERIFIED. Regression stability PASS. Overall verdict PARTIAL.

## Runtime and security closure pass

The prior mock accepted a caller-computed environment hash. All non-GET requests at the shared synthesis boundary now fail closed. Two verifier runs passed and all 421 tracked media hashes matched. Static frontmatter, relative link and instruction pattern checks cover 86 skills. Runtime compatibility remains NOT_VERIFIED. Zero of 63 authorized model probes ran because included-only usage could not be established.
