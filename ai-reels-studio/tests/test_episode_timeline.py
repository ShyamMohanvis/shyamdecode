import unittest
from pathlib import Path

import numpy as np

from src.overhaul.captions import load_cues
from src.overhaul.episode_audio import SOURCE as AUDIO_SOURCE, audio_slice
from src.overhaul.render import frame_at, captions_at, REVIEW
from src.overhaul.timeline import EVENTS, FPS, compile_frame
from src.overhaul.token_scene import compose, selected_chip, placement


class TimelineTest(unittest.TestCase):
    def test_first_token_and_successor(self):
        frames = range(EVENTS["start"], EVENTS["repeat"] + 1)
        states = [compile_frame(frame) for frame in frames]
        self.assertEqual({state.first_token_id for state in states}, {EVENTS["token"]["id"]})
        counts = [len(state.tokens) for state in states]
        self.assertEqual([b-a for a,b in zip(counts, counts[1:])].count(1), 1)
        self.assertEqual(counts, sorted(counts))
        self.assertEqual(states[-1].tokens, ("AI",))
        dock = EVENTS["dock"]
        self.assertEqual(compile_frame(dock-1).tokens, ())
        self.assertEqual(compile_frame(dock).tokens, ("AI",))
        self.assertEqual(selected_chip(compile_frame(dock)), selected_chip(states[-1]))

    def test_frame_order_and_cue(self):
        cues = load_cues(REVIEW / "captions_final.json")
        frame = EVENTS["dock"]
        self.assertIn("output", captions_at(frame / FPS, cues))
        expected = frame_at(frame / FPS, cues, True).tobytes()
        for other in (750, 510, 630, 749):
            frame_at(other / FPS, cues, True)
        self.assertEqual(frame_at(frame / FPS, cues, True).tobytes(), expected)
        key = tuple((x["start"], x["end"], x["text"]) for x in cues)
        self.assertIn(0, placement(key))

    @unittest.skipUnless(AUDIO_SOURCE.exists(), "Local episode_001_eleven_final_loudnorm.wav fixture not present")
    def test_audio_partition_at_dock(self):
        start, dock, stop = EVENTS["start"], EVENTS["dock"], EVENTS["repeat"]
        self.assertTrue(np.array_equal(audio_slice(start, stop-start), np.concatenate((
            audio_slice(start, dock-start), audio_slice(dock, stop-dock)
        ))))


if __name__ == "__main__":
    unittest.main()

