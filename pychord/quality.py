import functools
import re
import threading
from collections.abc import Iterator
from typing import Any, ClassVar, Literal, overload

from .constants.qualities import DEFAULT_QUALITIES, LEGACY_QUALITY_NAMES
from .constants.scales import RELATIVE_KEY_DICT
from .utils import augment, diminish, note_to_val


class Quality:
    """
    A chord quality, defined by its intervals.

    You should never need to create instances of this class yourself.

    Use :class:`QualityManager` if you need to define a new quality or
    override an existing one.

    :param name: Name of the quality.
    :param intervals: Intervals defining the quality.
    """

    def __init__(self, name: str, intervals: tuple[str, ...]) -> None:
        for interval in intervals:
            _parse_interval(interval)
        self._quality: str = name
        self._intervals = intervals

    def __str__(self) -> str:
        return self._quality

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Quality):
            raise TypeError(f"Cannot compare Quality object with {type(other)} object")
        return self.components == other.components

    @property
    def components(self) -> tuple[int, ...]:
        return tuple(_get_interval_pitch(i) for i in self._intervals)

    @property
    def intervals(self) -> list[str]:
        """
        The intervals definining the quality, e.g. ``["1", "3", "5"]`` or ``["1", "b3", "5", "b7"]``.
        """
        return list(self._intervals)

    @property
    def quality(self) -> str:
        """
        The name of the quality, e.g. ``"maj"``, ``"m7"``.
        """
        return self._quality

    @overload
    def get_components(self, root: str, visible: Literal[True]) -> list[str]: ...

    @overload
    def get_components(self, root: str, visible: Literal[False]) -> list[int]: ...

    @overload
    def get_components(self, root: str, visible: bool) -> list[str] | list[int]: ...

    def get_components(
        self, root: str = "C", visible: bool = False
    ) -> list[str] | list[int]:
        """Get components of chord quality

        :param str root: the root note of the chord
        :param bool visible: returns the name of notes if True
        :rtype: list[str|int]
        :return: components of chord quality
        """
        if visible:
            return [_apply_interval_to_note(root, i) for i in self._intervals]
        else:
            root_val = note_to_val(root)
            return [v + root_val for v in self.components]


class QualityManager:
    """
    Singleton class to manage the chord qualities.
    """

    _instance: ClassVar["QualityManager | None"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "QualityManager":
        with cls._lock:
            if cls._instance is None:
                singleton = super().__new__(cls)
                singleton.load_default_qualities()
                cls._instance = singleton
        return cls._instance

    def load_default_qualities(self) -> None:
        self._qualities = {q: Quality(q, c) for q, c in DEFAULT_QUALITIES}

    def get_quality(self, name: str, inversion: int = 0) -> Quality:
        """
        Get a quality by name.

        Names not in the table are parsed as a base quality followed by
        modifiers, e.g. ``"7(b9,#11)"``, ``"m7b5(11)"``, ``"madd11"``, ``"m7(omit5)"``.

        :param name: Name of the quality.
        :param inversion: Inversion to apply.
        :raises ValueError: If the quality is unknown.
        """
        q = self._qualities.get(name) or self._parse_quality(name)
        intervals = q._intervals
        for _ in range(inversion):
            intervals = _invert(intervals)
        # Return a new instance so that callers never share one with the table
        return Quality(q.quality, intervals)

    def _parse_quality(self, name: str) -> Quality:
        for i in range(len(name) - 1, -1, -1):
            base = self._qualities.get(name[:i])
            if base is None:
                continue
            intervals = _apply_modifiers(base._intervals, name[i:], bare=i > 0)
            if intervals is not None:
                return Quality(name, intervals)
        raise ValueError(f"Unknown quality: {name}")

    def get_qualities(self) -> dict[str, Quality]:
        """
        Return the qualities in the table, plus names removed from it in v1.6.0, keyed by name.

        Names that :meth:`get_quality` parses as a base quality plus modifiers,
        e.g. ``"7(b9,#11)"`` or ``"9no5"``, are not included, except for those
        that were in the table before v1.6.0, such as ``"m7b5"`` or ``"7(b9)"``.
        They are kept for backward compatibility, and their removal is under
        consideration. They are parsed from their base quality, so they follow
        overrides of it with :meth:`set_quality`, and are left out if they no
        longer parse.
        """
        qualities = dict(self._qualities)
        for name in LEGACY_QUALITY_NAMES:
            if name in qualities:
                continue
            try:
                qualities[name] = self._parse_quality(name)
            except ValueError:
                continue
        return qualities

    def get_recognized_qualities(self) -> dict[str, Quality]:
        """
        Return the qualities that :func:`~pychord.find_chords_from_notes` searches, keyed by name.

        These are the qualities in the table, followed by seventh chords from
        the table with their 5th or 3rd omitted, e.g. ``"9(no5)"``. When several
        qualities have the same notes, the one that comes first is returned.
        Unlike :meth:`get_qualities`, names removed from the table in v1.6.0,
        such as ``"m7b5"``, are not included.
        """
        return {**self._qualities, **dict(self._omission_qualities())}

    def _omission_qualities(self) -> Iterator[tuple[str, Quality]]:
        """
        Yield seventh chords from the table with their 5th or 3rd omitted.

        The 3rd is only omitted from four-note seventh chords, since tensions such as
        ``#9`` would otherwise stand in for it.
        """
        for degree in ("5", "3"):
            for name, base in self._qualities.items():
                if not _can_omit(base._intervals, degree):
                    continue
                omitted = f"{name}(no{degree})"
                try:
                    yield (
                        omitted,
                        self._qualities.get(omitted) or self._parse_quality(omitted),
                    )
                except ValueError:
                    continue

    def set_quality(self, name: str, intervals: tuple[str, ...]) -> None:
        """
        Define a new quality or override an existing one.

        This method will not affect any existing :class:`Chord` instances.

        :param name: Name of the quality, e.g. ``"m"``.
        :param intervals: Intervals defining the quality, e.g. ``["1", "b3", "5"]``.
        :raises ValueError: If any of the intervals is invalid.
        """
        self._qualities[name] = Quality(name, intervals)

    def find_quality_from_components(self, components: list[int]) -> Quality | None:
        """
        Find a quality from its components.

        :param components: Components of the quality.
        """
        for q in self._qualities.values():
            if list(q.components) == components:
                return Quality(q.quality, q._intervals)
        return None


_ALTERED = r"[b#](?:5|9|11|13)"
_TENSION = rf"{_ALTERED}|9|11|13"
_ADD = r"add[b#]?(?:2|4|6|9|11|13)"
_OMIT = r"(?:no|omit)[1-9]\d*"
_MODIFIER_RE = re.compile(rf"{_TENSION}|{_ADD}|{_OMIT}")
_TOKEN_RE = re.compile(rf"\(([^()]*)\)|({_ADD}|{_OMIT})|({_ALTERED})")


def _invert(intervals: tuple[str, ...]) -> tuple[str, ...]:
    """
    Move the lowest interval up by octaves until it is above the highest one.
    """
    _, max_offset = _parse_interval(intervals[-1])
    alterations, offset = _parse_interval(intervals[0])
    while offset < max_offset:
        offset += 7
    return (*intervals[1:], f"{alterations}{offset + 1}")


def _degree(interval: str) -> str:
    return interval.lstrip("b#")


def _can_omit(intervals: tuple[str, ...], degree: str) -> bool:
    is_seventh = any(_degree(i) == "7" for i in intervals)
    return is_seventh and (degree != "3" or len(intervals) <= 4)


def _is_omission(modifier: str) -> bool:
    return modifier.startswith(("no", "omit"))


def _apply_modifiers(
    base: tuple[str, ...], modifiers: str, bare: bool
) -> tuple[str, ...] | None:
    """
    Apply modifiers such as ``"(b9,#11)"``, ``"add9"`` or ``"no5"`` to the base intervals.

    :param base: Intervals of the base quality.
    :param modifiers: The rest of the quality name after the base.
    :param bare: Whether altered tensions without parentheses are allowed.
    :return: The resulting intervals, or None if ``modifiers`` cannot be parsed.
    :raises ValueError: If a modifier omits a degree the chord doesn't have,
        or fewer than two notes would remain.
    """
    items = _tokenize_modifiers(modifiers, bare)
    if items is None:
        return None

    # Apply modifiers in a fixed order so that the result doesn't depend on
    # the order they are written in: alterations replace any spelling of
    # their degree in the base, then tensions are added, then degrees omitted.
    omits = [i for i in items if _is_omission(i)]
    others = [i for i in items if not _is_omission(i)]
    altered = {_degree(i) for i in others if i.startswith(("b", "#"))}
    intervals = [i for i in base if _degree(i) not in altered]
    for item in others:
        interval = item.removeprefix("add")
        if interval not in intervals:
            intervals.append(interval)
    for item in omits:
        degree = item.removeprefix("omit").removeprefix("no")
        remaining = [i for i in intervals if _degree(i) != degree]
        if degree == "1" or len(remaining) == len(intervals):
            raise ValueError(f"Cannot omit degree {degree}")
        intervals = remaining
    if len(intervals) < 2:
        raise ValueError("A quality needs at least two notes")
    return tuple(sorted(intervals, key=_get_interval_pitch))


def _tokenize_modifiers(modifiers: str, bare: bool) -> list[str] | None:
    """
    Split modifiers such as ``"(b9,#11)add13"`` into ``["b9", "#11", "add13"]``.

    :return: The modifiers, or None if ``modifiers`` cannot be parsed.
    """
    items: list[str] = []
    pos = 0
    while pos < len(modifiers):
        m = _TOKEN_RE.match(modifiers, pos)
        if m is None:
            return None
        group, standalone, tension = m.groups()
        if group is not None:
            parts = [p.strip() for p in group.split(",")]
            if not all(_MODIFIER_RE.fullmatch(p) for p in parts):
                return None
            items.extend(parts)
        elif standalone is not None:
            items.append(standalone)
        elif bare:
            items.append(tension)
        else:
            return None
        pos = m.end()
    return items


def _apply_interval_to_note(root: str, interval: str) -> str:
    alterations, offset = _parse_interval(interval)

    # Apply the interval and alteration.
    notes_in_key = _scale_notes(root, "maj")
    note = notes_in_key[offset % 7]
    for alteration in alterations:
        if alteration == "#":
            note = augment(note)
        else:
            note = diminish(note)
    return note


def _get_interval_pitch(interval: str) -> int:
    alterations, offset = _parse_interval(interval)

    value = RELATIVE_KEY_DICT["maj"][offset % 7] + 12 * (offset // 7)
    for alteration in alterations:
        if alteration == "#":
            value += 1
        else:
            value -= 1
    return value


def _parse_interval(interval: str) -> tuple[str, int]:
    m = re.fullmatch(r"([b#]*)([1-9]\d*)", interval)
    if not m:
        raise ValueError(f"Invalid interval {interval}")
    alterations = m.group(1)
    offset = int(m.group(2)) - 1
    return alterations, offset


def scale_notes(root: str, mode: str) -> list[str]:
    """
    Return a new list of note names in the given scale.
    """
    return list(_scale_notes(root, mode))


@functools.lru_cache
def _scale_notes(root: str, mode: str) -> tuple[str, ...]:
    alphabet = ["C", "D", "E", "F", "G", "A", "B"]
    root_val = note_to_val(root)

    # Determine whether we use a flatted or sharped scale.
    if root == "F" or (len(root) > 1 and root[1] == "b"):
        alter = diminish
    else:
        alter = augment

    # Name notes in the key.
    notes = [root]
    index = alphabet.index(root[0])
    for offset in RELATIVE_KEY_DICT[mode][1:-1]:
        index = (index + 1) % 7
        note_val = (root_val + offset) % 12

        # Find the accidental to match the pitch.
        letter = alphabet[index]
        for note in [
            diminish(diminish(letter)),
            diminish(letter),
            letter,
            augment(letter),
            augment(augment(letter)),
        ]:
            if note_to_val(note) == note_val:
                notes.append(note)
                break
            note = alter(note)
        else:
            raise ValueError(f"{root}{mode} scale requires too many accidentals")

    return tuple(notes)
