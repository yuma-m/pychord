import re

from .constants.scales import RELATIVE_KEY_DICT
from .quality import Quality, QualityManager

# We accept notes with up to two flats or two sharps.
note_re = re.compile("[A-G](b{0,2}|#{0,2})")

inversion_re = re.compile("/([0-9]+)")


def _check_mode(mode: str) -> None:
    """Raise ValueError if mode is invalid"""
    if mode not in RELATIVE_KEY_DICT:
        raise ValueError(f"Invalid mode {mode}")


def _check_note(note: str) -> None:
    """Raise ValueError if note is invalid"""
    if not note_re.fullmatch(note):
        raise ValueError(f"Invalid note {note}")


def _match_slash_quality(rest: str) -> str:
    """
    Return the longest quality name containing a slash that ``rest`` starts with,
    so that e.g. ``"6/9"`` is not read as a slash chord or an inversion.

    :param rest: The chord name after the root.
    :return: The quality name, or ``""`` if none matches.
    """
    return max(
        (
            name
            for name in QualityManager()._qualities
            if "/" in name
            and rest.startswith(name)
            # Allow modifiers after 6/9, but don't split a longer inversion number.
            and not rest[len(name) : len(name) + 1].isdigit()
        ),
        key=len,
        default="",
    )


def parse(chord: str) -> tuple[str, Quality, int, str]:
    """
    Parse a string to get chord component.

    :param chord: Name of the chord.
    :return: (root, quality, inversion, on)
    """

    if len(chord) > 2 and chord[1:3] in ("bb", "##"):
        root = chord[:3]
        rest = chord[3:]
    elif len(chord) > 1 and chord[1] in ("b", "#"):
        root = chord[:2]
        rest = chord[2:]
    else:
        root = chord[:1]
        rest = chord[1:]

    _check_note(root)

    quality_name = _match_slash_quality(rest)
    rest = rest[len(quality_name) :]

    inversion = 0
    inversion_m = inversion_re.search(rest)
    if inversion_m:
        inversion = int(inversion_m.group(1))
        rest = inversion_re.sub("", rest, count=1)

    on_chord_idx = rest.find("/")
    if on_chord_idx >= 0:
        on = rest[on_chord_idx + 1 :]
        rest = rest[:on_chord_idx]
        _check_note(on)
    else:
        on = ""
    quality = QualityManager().get_quality(quality_name + rest, inversion)
    return root, quality, inversion, on


def parse_scale(scale: str) -> tuple[str, str]:
    """
    Parse a string representing a scale into its root and mode.
    """
    root = scale[:-3]
    mode = scale[-3:]

    _check_note(root)
    _check_mode(mode)

    return (root, mode)
