import unittest

from pychord import Chord
from pychord.analyzer import (
    find_chords_from_notes,
    get_all_rotated_notes,
    notes_to_positions,
)


class TestNotesToPositions(unittest.TestCase):
    def test_notes_to_positions(self):
        for notes, root, expected_positions in [
            (["C"], "C", [0]),
            (["C", "G"], "C", [0, 7]),
            (["D", "F#", "A"], "D", [0, 4, 7]),
            (["E", "G#", "B", "D"], "E", [0, 4, 7, 10]),
            (["Ab", "C", "Eb", "Bb"], "Ab", [0, 4, 7, 14]),
            (["F", "A", "C", "Eb", "G"], "F", [0, 4, 7, 10, 14]),
            (["G", "B", "D", "F", "A", "C"], "G", [0, 4, 7, 10, 14, 17]),
            (["A", "C#", "E", "G", "B", "D", "F#"], "A", [0, 4, 7, 10, 14, 17, 21]),
        ]:
            with self.subTest(notes=notes, root=root):
                self.assertEqual(notes_to_positions(notes, root), expected_positions)


class TestGetAllRotatedNotes(unittest.TestCase):
    def test_get_all_rotated_notes(self):
        for notes, expected_rotations in [
            (["C", "G"], [["C", "G"], ["G", "C"]]),
            (["C", "F", "G"], [["C", "F", "G"], ["F", "G", "C"], ["G", "C", "F"]]),
        ]:
            with self.subTest(notes=notes):
                self.assertEqual(get_all_rotated_notes(notes), expected_rotations)


class TestFindChordsFromNotes(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):
            find_chords_from_notes([])

    def test_find_chords_from_notes_with_octaves(self):
        with self.assertRaises(ValueError):
            find_chords_from_notes(["C4", "E4", "G4"])

    def test_find_chords_from_notes(self):
        """
        Validates that the specified notes translated to the expected chords.
        """
        for notes, expected_chord_strs in [
            (["C", "E", "G"], ["C"]),
            (["F#", "A", "D"], ["D/F#"]),
            (["B", "E", "G#"], ["E/B"]),
            (["Eb", "Gb", "A"], ["Ebdim"]),
            (["G", "C", "D"], ["Gsus4", "Csus2/G"]),
            (["Eb", "Gb", "A", "C"], ["Ebdim7", "Gbdim7/Eb", "Adim7/Eb", "Cdim7/Eb"]),
            (["F", "A", "Db"], ["Faug", "Aaug/F", "Dbaug/F"]),
            (["C", "E", "G", "D"], ["Cadd9"]),
            (["C", "D", "G", "Bb"], ["C7sus2", "Gmadd4/C"]),
            (["F#", "A", "C", "E"], ["F#m7-5", "Am6/F#", "C6b5/F#"]),
            (["C", "E", "F", "G"], ["Cadd4"]),
            (["C", "Eb", "F", "G"], ["Cmadd4", "F7sus2/C"]),
            (["C", "Eb", "G", "Bb", "F"], ["Cm7add11"]),
            (["C", "Eb", "G", "Bb", "D", "F", "A"], ["Cm13", "Bbmaj13/C", "F13/C"]),
            (["C", "E", "G", "B", "F"], ["Cmaj7add11"]),
            (["C", "Eb", "G", "B", "F"], ["Cmmaj7add11"]),
            (["C", "E", "G", "B", "A"], ["Cmaj7add13", "Am9/C"]),
            # Duplicated notes are ignored
            (["C", "E", "G", "C"], ["C"]),
            (["C", "E", "C", "G", "E"], ["C"]),
            (["E", "G", "C", "E"], ["C/E"]),
            (["C", "E", "G", "B#"], ["C"]),
        ]:
            with self.subTest(notes=notes):
                chords = find_chords_from_notes(notes)
                self.assertEqual([str(c) for c in chords], expected_chord_strs)

    def test_find_chords_with_omitted_degree(self):
        for notes, expected_chord_strs in [
            (["C", "G", "Bb"], ["C7(no3)"]),
            (["C", "E", "Bb"], ["C7(no5)"]),
            (["E", "Bb", "C"], ["C7(no5)/E"]),
            (["C", "Eb", "Bb"], ["Cm7(no5)"]),
            (["C", "E", "B"], ["CM7(no5)"]),
            (["C", "G", "B"], ["CM7(no3)"]),
            (["C", "E", "Bb", "D"], ["C9(no5)"]),
            # Exact matches take precedence over omissions
            (["C", "D", "G"], ["Csus2", "Gsus4/C"]),
            # Only seventh chords are searched with omissions
            (["C", "Bb", "D"], []),
            # The 3rd is not omitted from chords with tensions
            (["C", "G", "Bb", "Eb"], []),
            (["C", "Eb", "Bb", "D"], ["Cm9(no5)"]),
        ]:
            with self.subTest(notes=notes):
                chords = find_chords_from_notes(notes)
                self.assertEqual([str(c) for c in chords], expected_chord_strs)
                for chord in chords:
                    self.assertEqual(chord, Chord(str(chord)))

    def test_idempotence(self):
        for _ in range(2):
            chords = find_chords_from_notes(["Eb", "Gb", "Bbb", "Dbb"])
            self.assertEqual(
                chords,
                [
                    Chord("Ebdim7"),
                    Chord("Gbdim7/Eb"),
                    Chord("Adim7/Eb"),
                    Chord("Cdim7/Eb"),
                ],
            )
            self.assertEqual(
                chords[0].components(visible=True), ["Eb", "Gb", "Bbb", "Dbb"]
            )
