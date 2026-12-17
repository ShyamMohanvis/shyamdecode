import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.audit_and_fix_skills import compute_folder_hash
from tools.skill_learning import digest, record, restore_mirror_file, writer


class SkillLearningTests(unittest.TestCase):
    def test_no_change_duplicate_and_external_blocker(self):
        with TemporaryDirectory() as temporary:
            folder = Path(temporary) / "incidents"
            signature, evidence = digest(b"cause"), digest(b"evidence")
            self.assertEqual(record(folder, "skill"), "NO_CHANGE")
            self.assertFalse(folder.exists())
            self.assertEqual(record(folder, "skill", signature, evidence=evidence), "PROPOSED")
            self.assertEqual(record(folder, "skill", signature, evidence=evidence), "NO_CHANGE")
            external = digest(b"external")
            self.assertEqual(record(folder, "external", external, evidence=evidence, blocked=True), "BLOCKED")
            self.assertEqual(record(folder, "external", external, evidence=evidence), "BLOCKED")

    def test_attempt_limits_and_single_writer(self):
        with TemporaryDirectory() as temporary:
            folder = Path(temporary)
            signature, evidence, session = map(digest, (b"cause", b"evidence", b"session"))
            def attempt(candidate, problem=signature, run=session):
                return record(folder, "skill", problem, evidence=evidence, session=run, candidate=digest(candidate))
            self.assertEqual(attempt(b"one"), "PROPOSED")
            self.assertEqual(attempt(b"one"), "BLOCKED")
            self.assertEqual(attempt(b"two"), "PROPOSED")
            self.assertEqual(attempt(b"three", digest(b"second problem")), "BLOCKED")
            self.assertEqual(attempt(b"three", run=digest(b"new session")), "BLOCKED")
            with writer(folder), self.assertRaises(FileExistsError):
                attempt(b"four")

    def test_authorization_unknown_hash_concurrency_rollback_and_sync(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            skill = "shyam-visual-qa"
            source = root / ".agents/skills" / skill
            target = root / ".claude/skills" / skill
            for folder in (source, target):
                folder.mkdir(parents=True)
            canonical, mirror = source / "SKILL.md", target / "SKILL.md"
            canonical.write_bytes(b"verified")
            mirror.write_bytes(b"stale")
            expected = digest(b"stale")
            lock = {"skills": {skill: {"computedHash": compute_folder_hash(source)}}}
            (root / "skills-lock.json").write_text(json.dumps(lock))
            def repair(check=lambda: True, **options):
                return restore_mirror_file(root, skill, "SKILL.md", expected, check, **options)
            with self.assertRaises(PermissionError):
                repair()
            canonical.write_bytes(b"unknown")
            with self.assertRaisesRegex(ValueError, "canonical drift"):
                repair(authorized=True)
            canonical.write_bytes(b"verified")
            mirror.write_bytes(b"parallel edit")
            with self.assertRaisesRegex(ValueError, "preimage changed"):
                repair(authorized=True)
            mirror.write_bytes(b"stale")
            self.assertEqual(repair(lambda: False, authorized=True), "ROLLED_BACK")
            self.assertEqual(mirror.read_bytes(), b"stale")
            self.assertEqual(repair(authorized=True), "APPLIED")
            self.assertEqual(mirror.read_bytes(), canonical.read_bytes())

    def test_contract_installed(self):
        root = Path(__file__).resolve().parents[1]
        self.assertIn("proposal-only", (root / "review/skill-learning/OPERATING_CONTRACT.md").read_text(encoding="utf-8"))

class LessonRetrievalTests(unittest.TestCase):
    def test_lifecycle_scope_dedup_rejected_and_stale(self):
        from tools.skill_learning import retrieve_lessons, save_lesson

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            skill = "shyam-visual-qa"
            folder = root / ".agents/skills" / skill
            folder.mkdir(parents=True)
            definition = folder / "SKILL.md"
            definition.write_text("Fixture skill")
            lock = {"skills": {skill: {"computedHash": compute_folder_hash(folder)}}}
            (root / "skills-lock.json").write_text(json.dumps(lock))
            scope = (root, "captions", skill, "phone")
            incidents = root / "review/skill-learning/incidents"
            # Exercise the same check against a failing baseline and a distinct holdout.
            def compose(words, checks):
                return " ".join(words) if "normalize-space" in checks else "  ".join(words)
            self.assertNotEqual(compose(["two", "words"], []), "two words")
            signature, evidence, candidate, session = map(digest, (b"spacing", b"baseline failed", b"normalize-space", b"fixture"))
            record(incidents, "code", signature, evidence=evidence)
            record(incidents, "code", signature, evidence=evidence, candidate=candidate, session=session)
            self.assertEqual(retrieve_lessons(*scope), [])
            self.assertEqual(compose(["two", "words"], ["normalize-space"]), "two words")
            self.assertEqual(compose(["one"], ["normalize-space"]), "one")
            self.assertEqual(compose(["a", "longer", "example"], ["normalize-space"]), "a longer example")
            validation = digest(b"baseline, positive, negative and holdout checked")
            save_lesson(*scope, "code", signature, "normalize-space", validation, "VALIDATED")
            save_lesson(*scope, "code", signature, "  normalize-space ", validation, "VALIDATED")
            lessons = retrieve_lessons(*scope, defect="code")
            self.assertEqual(len(lessons), 1)
            self.assertEqual(lessons[0]["evidence"], evidence)
            self.assertEqual(compose(["new", "task"], [r["check"] for r in lessons]), "new task")
            self.assertEqual(retrieve_lessons(root, "motion", skill, "phone"), [])
            self.assertEqual(retrieve_lessons(root, "captions", skill, "desktop"), [])
            self.assertEqual(retrieve_lessons(*scope, defect="routing"), [])
            save_lesson(*scope, "code", signature, "normalize-space", validation, "REJECTED")
            self.assertEqual(retrieve_lessons(*scope), [])
            save_lesson(*scope, "code", signature, "different-check", validation, "VALIDATED")
            definition.write_text("Changed skill")
            self.assertEqual(retrieve_lessons(*scope), [])
