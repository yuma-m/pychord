import unittest

from pychord import Chord


class TestChordComponent(unittest.TestCase):
    def test_chord_components(self):
        """
        Validates if a chord is made up of specified qualities and notes.
        """
        for chord, expected_qualities, expected_notes in [
            # Major chords with all supported accidentals.
            ("Abb", [7, 11, 14], ["Abb", "Cb", "Ebb"]),
            ("Ab", [8, 12, 15], ["Ab", "C", "Eb"]),
            ("A", [9, 13, 16], ["A", "C#", "E"]),
            ("A#", [10, 14, 17], ["A#", "C##", "E#"]),
            ("Bbb", [9, 13, 16], ["Bbb", "Db", "Fb"]),
            ("Bb", [10, 14, 17], ["Bb", "D", "F"]),
            ("B", [11, 15, 18], ["B", "D#", "F#"]),
            ("B#", [0, 4, 7], ["B#", "D##", "F##"]),
            ("Cbb", [10, 14, 17], ["Cbb", "Ebb", "Gbb"]),
            ("Cb", [11, 15, 18], ["Cb", "Eb", "Gb"]),
            ("C", [0, 4, 7], ["C", "E", "G"]),
            ("C#", [1, 5, 8], ["C#", "E#", "G#"]),
            ("C##", [2, 6, 9], ["C##", "E##", "G##"]),
            ("Dbb", [0, 4, 7], ["Dbb", "Fb", "Abb"]),
            ("Db", [1, 5, 8], ["Db", "F", "Ab"]),
            ("D", [2, 6, 9], ["D", "F#", "A"]),
            ("D#", [3, 7, 10], ["D#", "F##", "A#"]),
            ("Ebb", [2, 6, 9], ["Ebb", "Gb", "Bbb"]),
            ("Eb", [3, 7, 10], ["Eb", "G", "Bb"]),
            ("E", [4, 8, 11], ["E", "G#", "B"]),
            ("E#", [5, 9, 12], ["E#", "G##", "B#"]),
            ("Fb", [4, 8, 11], ["Fb", "Ab", "Cb"]),
            ("F", [5, 9, 12], ["F", "A", "C"]),
            ("F#", [6, 10, 13], ["F#", "A#", "C#"]),
            ("F##", [7, 11, 14], ["F##", "A##", "C##"]),
            ("Gbb", [5, 9, 12], ["Gbb", "Bbb", "Dbb"]),
            ("Gb", [6, 10, 13], ["Gb", "Bb", "Db"]),
            ("G", [7, 11, 14], ["G", "B", "D"]),
            ("G#", [8, 12, 15], ["G#", "B#", "D#"]),
            # Other chords.
            ("Am", [9, 12, 16], ["A", "C", "E"]),
            ("Cbm", [11, 14, 18], ["Cb", "Ebb", "Gb"]),
            ("Gm", [7, 10, 14], ["G", "Bb", "D"]),
            ("Bdim", [11, 14, 17], ["B", "D", "F"]),
            ("Cdim", [0, 3, 6], ["C", "Eb", "Gb"]),
            ("Dbdim", [1, 4, 7], ["Db", "Fb", "Abb"]),
            ("Ddim", [2, 5, 8], ["D", "F", "Ab"]),
            ("Gbdim", [6, 9, 12], ["Gb", "Bbb", "Dbb"]),
            ("Gdim", [7, 10, 13], ["G", "Bb", "Db"]),
            ("Cdim7", [0, 3, 6, 9], ["C", "Eb", "Gb", "Bbb"]),
            ("Dbdim7", [1, 4, 7, 10], ["Db", "Fb", "Abb", "Cbb"]),
            ("Dbaug", [1, 5, 9], ["Db", "F", "A"]),
            ("Eaug", [4, 8, 12], ["E", "G#", "B#"]),
            ("CM9/D", [-10, 0, 4, 7, 11], ["D", "C", "E", "G", "B"]),
            ("Db/C#", [1, 5, 8], ["C#", "F", "Ab"]),
            ("C/B#", [0, 4, 7], ["B#", "E", "G"]),
            ("Fsus4", [5, 10, 12], ["F", "Bb", "C"]),
            ("G7", [7, 11, 14, 17], ["G", "B", "D", "F"]),
            ("G7sus2", [7, 9, 14, 17], ["G", "A", "D", "F"]),
            ("G7b9", [7, 11, 14, 17, 20], ["G", "B", "D", "F", "Ab"]),
            ("G7#11", [7, 11, 14, 17, 25], ["G", "B", "D", "F", "C#"]),
            ("Gm7", [7, 10, 14, 17], ["G", "Bb", "D", "F"]),
            ("C6", [0, 4, 7, 9], ["C", "E", "G", "A"]),
            ("C6/9", [0, 4, 7, 9, 14], ["C", "E", "G", "A", "D"]),
            ("Cm6/9", [0, 3, 7, 9, 14], ["C", "Eb", "G", "A", "D"]),
            ("C#m7b9b5", [1, 4, 7, 11, 14], ["C#", "E", "G", "B", "D"]),
            ("Db5", [1, 8], ["Db", "Ab"]),
            ("D(b5)", [2, 6, 8], ["D", "F#", "Ab"]),
            ("Cno5", [0, 4], ["C", "E"]),
            ("Gm7/3/C", [12, 17, 19, 22, 26], ["C", "F", "G", "Bb", "D"]),
            ("Cadd4", [0, 4, 5, 7], ["C", "E", "F", "G"]),
            ("CMadd4", [0, 4, 5, 7], ["C", "E", "F", "G"]),
            ("Cmadd4", [0, 3, 5, 7], ["C", "Eb", "F", "G"]),
            ("Csus4add9", [0, 5, 7, 14], ["C", "F", "G", "D"]),
            ("Cm7add11", [0, 3, 7, 10, 17], ["C", "Eb", "G", "Bb", "F"]),
            ("CM7add11", [0, 4, 7, 11, 17], ["C", "E", "G", "B", "F"]),
            ("Dm7b5", [2, 5, 8, 12], ["D", "F", "Ab", "C"]),
            ("Bm7-5", [11, 14, 17, 21], ["B", "D", "F", "A"]),
            ("Ebm7b5", [3, 6, 9, 13], ["Eb", "Gb", "Bbb", "Db"]),
            ("CmM7add11", [0, 3, 7, 11, 17], ["C", "Eb", "G", "B", "F"]),
            ("CM7add13", [0, 4, 7, 11, 21], ["C", "E", "G", "B", "A"]),
            ("C11", [0, 4, 7, 10, 14, 17], ["C", "E", "G", "Bb", "D", "F"]),
            ("C13", [0, 4, 7, 10, 14, 17, 21], ["C", "E", "G", "Bb", "D", "F", "A"]),
            (
                "Cm13",
                [0, 3, 7, 10, 14, 17, 21],
                ["C", "Eb", "G", "Bb", "D", "F", "A"],
            ),
        ]:
            with self.subTest(chord=chord):
                c = Chord(chord)
                self.assertEqual(c.components(visible=False), expected_qualities)
                self.assertEqual(c.components(visible=True), expected_notes)

    def test_major_add9(self):
        # major add 9 is a major chord with a Major ninth
        base = Chord("C")
        base0 = list(base.components(visible=False))
        base1 = list(base.components(visible=True))
        c = Chord("CMadd9")
        com0 = c.components(visible=False)
        self.assertEqual(com0, [*base0, 14])
        com1 = c.components(visible=True)
        self.assertEqual(com1, [*base1, "D"])

    def test_too_many_accidentals(self):
        for chord in [
            "A##",
            "B##",
            "D##",
            "E##",
            "Fbb",
            "G##",
        ]:
            with self.subTest(chord=chord):
                c = Chord(chord)
                with self.assertRaises(ValueError) as cm:
                    c.components()
                self.assertEqual(
                    str(cm.exception),
                    f"{chord}maj scale requires too many accidentals",
                )


class TestChordComponentWithPitch(unittest.TestCase):
    def test_basic_chords_with_pitch(self):
        """
        Validates if a chord with pitch is correctly calculated.
        """
        for chord, root_pitch, expected in [
            ("C", 1, ["C1", "E1", "G1"]),
            ("Am", 2, ["A2", "C3", "E3"]),
            ("Dm7/G", 3, ["G3", "D4", "F4", "A4", "C5"]),
            ("Db/C#", 4, ["C#4", "F4", "Ab4"]),
            ("Eadd9", 5, ["E5", "G#5", "B5", "F#6"]),
            # The octave number changes between B and C, also for Cb and B#
            ("Abm", 4, ["Ab4", "Cb5", "Eb5"]),
            ("C#M7", 4, ["C#4", "E#4", "G#4", "B#4"]),
            ("Cb", 4, ["Cb4", "Eb4", "Gb4"]),
            ("B#", 4, ["B#4", "D##5", "F##5"]),
            ("Abm/Cb", 4, ["Cb4", "Ab4", "Eb5"]),
            # The bass note is less than an octave below an inversion
            ("Cm7/3/F", 4, ["F4", "Bb4", "C5", "Eb5", "G5"]),
            ("Gm7/3/C", 4, ["C5", "F5", "G5", "Bb5", "D6"]),
            ("F/2/C", 4, ["C5", "F5", "A5"]),
        ]:
            with self.subTest(chord=chord, root_pitch=root_pitch):
                c = Chord(chord)
                self.assertEqual(
                    c.components_with_pitch(root_pitch=root_pitch), expected
                )

    def test_first_order_inversion(self):
        c = Chord("G/1")
        com = c.components_with_pitch(root_pitch=4)
        self.assertEqual(com, ["B4", "D5", "G5"])
        c2 = Chord("G13b9/1")
        com2 = c2.components_with_pitch(root_pitch=4)
        self.assertEqual(com2, ["B4", "D5", "F5", "Ab5", "C6", "E6", "G6"])

    def test_second_order_inversion(self):
        c = Chord("G/2")
        com = c.components_with_pitch(root_pitch=4)
        self.assertEqual(com, ["D5", "G5", "B5"])
        c2 = Chord("G13b9/2")
        com2 = c2.components_with_pitch(root_pitch=4)
        self.assertEqual(com2, ["D5", "F5", "Ab5", "C6", "E6", "G6", "B6"])

    def test_third_order_inversion(self):
        c = Chord("Cm7/3")
        com = c.components_with_pitch(root_pitch=4)
        self.assertEqual(com, ["Bb4", "C5", "Eb5", "G5"])
        c2 = Chord("F#7/3")
        com2 = c2.components_with_pitch(root_pitch=4)
        self.assertEqual(com2, ["E5", "F#5", "A#5", "C#6"])
        c3 = Chord("G13b9/3")
        com3 = c3.components_with_pitch(root_pitch=4)
        self.assertEqual(com3, ["F5", "Ab5", "C6", "E6", "G6", "B6", "D7"])

    def test_fourth_order_inversion(self):
        c = Chord("F7b9")
        com = c.components_with_pitch(root_pitch=4)
        self.assertEqual(com, ["F4", "A4", "C5", "Eb5", "Gb5"])
        c2 = Chord("G13b9/4")
        com2 = c2.components_with_pitch(root_pitch=4)
        self.assertEqual(com2, ["Ab5", "C6", "E6", "G6", "B6", "D7", "F7"])

    def test_fifth_order_inversion(self):
        c = Chord("G13b9/5")
        com = c.components_with_pitch(root_pitch=4)
        self.assertEqual(com, ["C6", "E6", "G6", "B6", "D7", "F7", "Ab7"])
