import unittest

from pychord import Chord


class TestChordTranspose(unittest.TestCase):
    def test_transpose_zero(self):
        c = Chord("Am")
        c.transpose(0)
        self.assertEqual(c.root, "A")
        self.assertEqual(c.quality.quality, "m")
        self.assertEqual(c, Chord("Am"))

    def test_transpose_positive(self):
        c = Chord("Am")
        c.transpose(3)
        self.assertEqual(c.root, "C")
        self.assertEqual(c.quality.quality, "m")
        self.assertEqual(c, Chord("Cm"))

    def test_transpose_negative(self):
        c = Chord("Am")
        c.transpose(-4)
        self.assertEqual(c.root, "F")
        self.assertEqual(c.quality.quality, "m")
        self.assertEqual(c, Chord("Fm"))

    def test_transpose_slash(self):
        c = Chord("Am7/G")
        c.transpose(3)
        self.assertEqual(c.root, "C")
        self.assertEqual(c.quality.quality, "m7")
        self.assertEqual(c.on, "Bb")
        self.assertEqual(c._chord, Chord("Cm7/Bb")._chord)
        self.assertEqual(c.quality.components, Chord("Cm7/Bb").quality.components)
        self.assertEqual(c, Chord("Cm7/Bb"))

    def test_transpose_inversion(self):
        c = Chord("Am7/3")
        c.transpose(3)
        self.assertEqual(c.root, "C")
        self.assertEqual(c.quality.quality, "m7")
        self.assertEqual(c.chord, "Cm7/3")
        self.assertEqual(c.components(), Chord("Cm7/3").components())

    def test_transpose_inversion_slash(self):
        c = Chord("Cm7/3/F")
        c.transpose(2)
        self.assertEqual(c.chord, "Dm7/3/G")
        self.assertEqual(c.components(), Chord("Dm7/3/G").components())

    def test_transpose_quality_with_slash(self):
        c = Chord("C6/9/E")
        c.transpose(5)
        self.assertEqual(c.chord, "F6/9/A")
        self.assertEqual(c.components(), Chord("F69/A").components())

    def test_transpose_slash_bass_spelling(self):
        for chord, trans, scale, expected in [
            # The bass keeps its interval above the root
            ("C/E", 2, "C", "D/F#"),
            ("C/E", -1, "C", "B/D#"),
            ("C/E", 1, "C", "Db/F"),
            ("C/Bb", 2, "C", "D/C"),
            ("C/Gb", 2, "C", "D/Ab"),
            ("Cm/Eb", 1, "C", "Dbm/Fb"),
            ("D/F#", -2, "C", "C/E"),
            ("F/A", 1, "E", "F#/A#"),
            # A double accidental falls back to the new root's key
            ("C#/F", 0, "C", "Db/F"),
            ("C/B#", 2, "C", "D/D"),
        ]:
            with self.subTest(chord=chord, trans=trans, scale=scale):
                c = Chord(chord)
                c.transpose(trans, scale)
                self.assertEqual(c.chord, expected)
                self.assertEqual(c, Chord(expected))

    def test_invalid_transpose_type(self):
        c = Chord("Am")
        self.assertRaises(TypeError, c.transpose, "A")

    def test_transpose_eq1(self):
        c = Chord("C")
        c.transpose(1)
        self.assertEqual(c, Chord("C#"))
        self.assertEqual(c, Chord("Db"))

    def test_transpose_eq2(self):
        c = Chord("C")
        c.transpose(2)
        self.assertEqual(c, Chord("D"))
