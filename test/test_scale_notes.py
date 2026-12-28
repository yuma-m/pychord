import unittest

from pychord import Chord
from pychord.quality import scale_notes


class TestScaleNotes(unittest.TestCase):
    def test_mutating_scale_notes_does_not_change_chords(self):
        notes = scale_notes("C", "maj")
        original_third = notes[2]
        try:
            notes[2] = "F"

            self.assertEqual(Chord("C").components(), ["C", "E", "G"])
            self.assertEqual(str(Chord.from_note_index(3, "", "Cmaj")), "E")
            self.assertEqual(scale_notes("C", "maj")[2], "E")
        finally:
            notes[2] = original_third
