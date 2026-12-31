import unittest

from pychord.utils import augment, diminish, note_to_val


class TestUtils(unittest.TestCase):
    def test_augment(self):
        self.assertEqual(augment("Cb"), "C")
        self.assertEqual(augment("C"), "C#")
        self.assertEqual(augment("C#"), "C##")

    def test_diminish(self):
        self.assertEqual(diminish("Cb"), "Cbb")
        self.assertEqual(diminish("C"), "Cb")
        self.assertEqual(diminish("C#"), "C")

    def test_note_to_val(self):
        self.assertEqual(note_to_val("C"), 0)

    def test_note_to_val_invalid(self):
        for note in ["", "X", "C4", "E\n", "Cx"]:
            with self.subTest(note=note):
                with self.assertRaises(ValueError) as cm:
                    note_to_val(note)
                self.assertEqual(str(cm.exception), f"Unknown note {note}")
