import unittest
from src.audio.sound_events import codegeex_events, remap_events

class SoundEditing(unittest.TestCase):
    def test_internal_cut_after_anchor_and_shifted_object(self):
        spans=[dict(source_frames=[0,110],output_frames=[0,110]),dict(source_frames=[119,300],output_frames=[110,291])]
        def mapped(convert):
            return remap_events(codegeex_events('test',convert,180),spans)
        self.assertEqual([e.global_frame for e in mapped(100)],[128,204])
        self.assertEqual([e.global_frame for e in mapped(104)],[132,204])
        self.assertEqual([e.event_id for e in mapped(78)],['codegeex.test_pass'])
