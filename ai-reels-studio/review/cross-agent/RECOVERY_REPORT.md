# Backup and recovery verification

The source payload contains 5,153 files totaling 303,657,127 bytes. Streaming SHA-256 validation normalized hex values with strip().lower() and checked 64-character hexadecimal encoding. All 5,153 backup files match their manifest hashes. All 5,153 corresponding current source files match the captured hashes. There are zero missing source files, unreadable files, invalid hashes, corrupt backup payloads, or post-capture source changes.

The backup's own BACKUP_SHA256.json is metadata created after the source-payload inventory and must not be counted as a source file. The earlier expected count of 5,152 excluded the generated evidence directory wholesale while still counting its baseline entry in the backup, producing a scope mismatch. BASELINE.json is generated audit evidence and exists in the backup. Supplemental evidence is also stored under the separate 20261124-020033-supplemental directory.

Source payload inventory: PASS. Backup metadata: one self-describing hash manifest. Generated audit evidence: BASELINE.json included in payload, later reports are separate evidence and not required for source recovery. Exclusions: MP4, WAV, MP3, M4A, node_modules, .git, output, renders, dist, frames, caches, virtual environments, and .env files. This is not a complete production-media backup.

Representative isolated restoration: PASS, 21 files including all seven Shyam SKILL.md definitions, policies, config, test, TS/Python sources, support references and PNG. All restored hashes match. Restore outside live project only, preserving project-relative paths.
