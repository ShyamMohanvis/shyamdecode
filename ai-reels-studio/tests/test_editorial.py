import copy
import json
import tempfile
import unittest
from pathlib import Path

from src.overhaul.editorial.scenes import render_frame
from src.overhaul.editorial.theme import text_layer
from src.overhaul.editorial.timeline import Episode


class EditorialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = Path("episodes/ep002-cache/episode.json")
        cls.data = json.loads(cls.sample.read_text(encoding="utf-8-sig"))

    def episode(self, change):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)
        (path/"script.txt").write_text("A test script.", encoding="utf-8")
        data = copy.deepcopy(self.data)
        change(data)
        manifest = path/"episode.json"
        manifest.write_text(json.dumps(data), encoding="utf-8")
        return Episode(manifest)

    def test_object_continuity_and_determinism(self):
        ep = Episode(self.sample)
        self.assertEqual(list(ep.objects(57)), list(ep.objects(58)))
        self.assertEqual(list(ep.objects(94))[0][1].xy, (360,685))
        self.assertEqual(render_frame(ep,75).tobytes(), render_frame(ep,75).tobytes())

    def test_approval_and_silent_proof_limits(self):
        ep = Episode(self.sample)
        ep.require("proof")
        with self.assertRaises(ValueError):
            ep.require("publication")
        pending = self.episode(lambda data: data["approvals"].pop("storyboard"))
        with self.assertRaises(ValueError):
            pending.require("proof")

    def test_education_rejects_branding(self):
        with self.assertRaisesRegex(ValueError,"only in"):
            self.episode(lambda data: data["beats"][0].update(annotation="@shyam.decode"))

    def test_caption_orphan_and_outro_suppression(self):
        with self.assertRaises(ValueError):
            self.episode(lambda data: data["captions"][0].update(lines=["test"]))
        ep = Episode(self.sample)
        self.assertIsNone(ep.caption(ep.outro_start))

    def test_devanagari_shaping_path(self):
        layer = text_layer(chr(0x0915)+chr(0x093f),38,"#F3F6FF")
        self.assertIsNotNone(layer.getbbox())


if __name__ == "__main__":
    unittest.main()
