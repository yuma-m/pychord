from collections.abc import Callable

from .chord import Chord
from .quality import Quality, QualityManager, _degree
from .utils import note_to_val


def find_chords_from_notes(notes: list[str]) -> list[Chord]:
    """
    Find possible chords consisting of the given notes.

    Notes repeating a pitch that already appeared (e.g. octave doublings) are ignored.

    If no chord matches exactly, seventh chords missing their 5th or 3rd are
    searched for and named with a ``noN`` modifier, e.g. ``C7(no5)``.

    :param notes: List of notes arranged from lower note, e.g. ``["C", "Eb", "G"]``.
    """
    if not notes:
        raise ValueError("Please specify notes which consist a chord.")
    notes = _remove_duplicate_notes(notes)
    chords = _find_chords(notes, _find_quality)
    return chords or _find_chords(notes, _find_quality_with_omission)


def _find_chords(
    notes: list[str], find_quality: Callable[[list[int]], str | None]
) -> list[Chord]:
    root = notes[0]
    chords = []
    for rotated_notes in get_all_rotated_notes(notes):
        rotated_root = rotated_notes[0]
        positions = notes_to_positions(rotated_notes, rotated_root)
        quality = find_quality(positions)
        if quality is None:
            continue
        if rotated_root == root:
            chord = f"{root}{quality}"
        else:
            chord = f"{rotated_root}{quality}/{root}"
        chords.append(Chord(chord))
    return chords


def _find_quality(positions: list[int]) -> str | None:
    quality = QualityManager().find_quality_from_components(positions)
    return None if quality is None else quality.quality


def _find_quality_with_omission(positions: list[int]) -> str | None:
    """
    Find a seventh chord quality that matches the positions with its 5th or 3rd omitted.

    The 3rd is only omitted from four-note seventh chords, since tensions such as
    ``#9`` would otherwise stand in for it. Among qualities with the same notes,
    the first one in the table wins, e.g. ``7(no3)`` over ``m7(no3)``.
    """
    manager = QualityManager()
    for degree in ("5", "3"):
        for name, base in manager.get_qualities().items():
            if not _can_omit(base, degree):
                continue
            try:
                quality = manager.get_quality(f"{name}(no{degree})")
            except ValueError:
                continue
            if list(quality.components) == positions:
                return quality.quality
    return None


def _can_omit(base: Quality, degree: str) -> bool:
    intervals = base.intervals
    is_seventh = any(_degree(i) == "7" for i in intervals)
    return is_seventh and (degree != "3" or len(intervals) <= 4)


def notes_to_positions(notes: list[str], root: str) -> list[int]:
    """
    Get notes positions from the root note.

    >>> notes_to_positions(["C", "E", "G"], "C")
    [0, 4, 7]

    :param notes: List of notes.
    :param root: Root note.
    """
    root_pos = note_to_val(root)
    current_pos = root_pos
    positions = []
    for note in notes:
        note_pos = note_to_val(note)
        if note_pos < current_pos:
            note_pos += 12 * ((current_pos - note_pos) // 12 + 1)
        positions.append(note_pos - root_pos)
        current_pos = note_pos
    return positions


def _remove_duplicate_notes(notes: list[str]) -> list[str]:
    """
    Remove notes with the same pitch as a previous note, keeping the order.

    _remove_duplicate_notes([C,E,G,C]) -> [C,E,G]
    """
    unique_notes = []
    seen_values = set()
    for note in notes:
        value = note_to_val(note)
        if value not in seen_values:
            seen_values.add(value)
            unique_notes.append(note)
    return unique_notes


def get_all_rotated_notes(notes: list[str]) -> list[list[str]]:
    """
    Get all rotated notes.

    get_all_rotated_notes([A,C,E]) -> [[A,C,E],[C,E,A],[E,A,C]]
    """
    notes_list = []
    for x in range(len(notes)):
        notes_list.append(notes[x:] + notes[:x])
    return notes_list
