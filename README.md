![PyChord](https://github.com/yuma-m/pychord/raw/main/pychord.png)

# PyChord

[![PyPI](https://img.shields.io/pypi/v/pychord)](https://pypi.org/project/pychord/)
[![Python versions](https://img.shields.io/pypi/pyversions/pychord)](https://pypi.org/project/pychord/)
[![Build Status](https://github.com/yuma-m/pychord/actions/workflows/build.yml/badge.svg)](https://github.com/yuma-m/pychord/actions/workflows/build.yml)
[![Documentation Status](https://readthedocs.org/projects/pychord/badge/?version=latest)](https://pychord.readthedocs.io/en/latest/?badge=latest)
[![License: MIT](https://img.shields.io/pypi/l/pychord)](./LICENSE)

## Overview

PyChord is a pure-Python library for working with musical chords. It parses chord names,
lists component notes, transposes chords and progressions, and finds chords from a set of notes.

## Installation

PyChord supports Python 3.11 and above.

```sh
$ pip install pychord
```

## Basic Usage

### Create a chord

```python
>>> from pychord import Chord
>>> c = Chord("Am7")
>>> c
<Chord: Am7>
>>> c = Chord("Am7/G")
>>> c.root, str(c.quality), c.on
('A', 'm7', 'G')
```

Unknown chord names raise `ValueError`:

```python
>>> Chord("Cfoo")
Traceback (most recent call last):
  ...
ValueError: Unknown quality: foo
```

### Transpose a chord

```python
>>> c = Chord("Am7/G")
>>> c.transpose(3)
>>> c
<Chord: Cm7/Bb>
```

Pass a key as the second argument to control whether sharps or flats are used:

```python
>>> c = Chord("C")
>>> c.transpose(1)
>>> c
<Chord: Db>
>>> c = Chord("C")
>>> c.transpose(1, "D")
>>> c
<Chord: C#>
```

### Get component notes

```python
>>> c = Chord("Am7")
>>> c.components()
['A', 'C', 'E', 'G']
>>> c.components_with_pitch(root_pitch=3)
['A3', 'C4', 'E4', 'G4']
>>> c.components(visible=False)  # semitones from C
[9, 12, 16, 19]
```

### Compare chords

```python
>>> Chord("C") == Chord("D")
False
>>> Chord("C#") == Chord("Db")
True
```

### Find chords from notes

Pass the notes from lowest to highest. The first note is treated as the bass,
which may differ from the chord root. The function checks rotations of the
input; it does not try every ordering of the same notes. If nothing matches
exactly, seventh chords missing their 5th or 3rd are also recognized.

```python
>>> from pychord import find_chords_from_notes
>>> find_chords_from_notes(["C", "E", "G"])
[<Chord: C>]
>>> find_chords_from_notes(["E", "G", "C"])
[<Chord: C/E>]
>>> find_chords_from_notes(["C", "G", "E"])
[]
>>> find_chords_from_notes(["F#", "A", "C", "D"])
[<Chord: D7/F#>]
>>> find_chords_from_notes(["F", "G", "C"])
[<Chord: Fsus2>, <Chord: Csus4/F>]
>>> find_chords_from_notes(["C", "G", "Bb"])
[<Chord: C7(no3)>]
```

### Chord progressions

```python
>>> from pychord import ChordProgression
>>> cp = ChordProgression(["C", "G/B", "Am"])
>>> cp
<ChordProgression: C | G/B | Am>

>>> cp.append("Em/G")
>>> cp
<ChordProgression: C | G/B | Am | Em/G>

>>> cp.transpose(+3)
>>> cp
<ChordProgression: Eb | Bb/D | Cm | Gm/Bb>

>>> cp[1]
<Chord: Bb/D>
>>> len(cp)
4

>>> cp.insert(1, "Fm")
>>> cp.pop()
<Chord: Gm/Bb>
>>> cp + ChordProgression(["Fm", "Bb7"])
<ChordProgression: Eb | Fm | Bb/D | Cm | Fm | Bb7>
```

## Advanced Usage

### Create a chord from a scale degree

```python
>>> Chord.from_note_index(note=1, quality="", scale="Cmaj")  # I of C major
<Chord: C>
>>> Chord.from_note_index(note=3, quality="m7", scale="Fmaj")  # IIIm7 of F major
<Chord: Am7>
>>> Chord.from_note_index(note=5, quality="7", scale="Amin")  # V7 of A minor
<Chord: E7>
```

### Supported and custom chord qualities

Base qualities are defined in [`pychord/constants/qualities.py`](./pychord/constants/qualities.py)
and can be listed with `QualityManager().get_qualities()`. The list doesn't include names built from
a base quality and modifiers, such as `7(b9,#11)` or `9no5`, except for those that were in the table
before v1.6.0, such as `m7b5` or `7(b9)`. They are kept for backward compatibility, and their removal
is under consideration.

`QualityManager().get_recognized_qualities()` lists the qualities that `find_chords_from_notes`
searches: the base qualities in the table, followed by seventh chords with their 5th or 3rd omitted,
such as `9(no5)`.

Other names are read as a base quality followed by modifiers:

- tensions and alterations in parentheses, optionally comma-separated: `C7(b9,#11)`, `C7(b9)(13)`, `Cm7(9)`
- altered tensions without parentheses after a base quality: `Cm7b9`, `C9#11`
- `addN` to add a degree: `Cmadd11`
- `noN` or `omitN` to drop a degree: `Cm7(omit5)`, `C9(no3)`

An alteration replaces the base quality's note of the same degree, so `C7(b5)` has no perfect fifth
and `Cdim(#5)` has no flat fifth. Omissions apply last, so the order of modifiers doesn't matter.
Different spellings of the same notes compare equal.

```python
>>> Chord("C7(b9,#11)").components()
['C', 'E', 'G', 'Bb', 'Db', 'F#']
>>> Chord("Cm7(omit5)").components()
['C', 'Eb', 'Bb']
>>> Chord("C7(b9)") == Chord("C7b9") == Chord("C7-9")
True
```

You can add a new quality or override an existing one. The change applies process-wide
to chords created afterwards, including names built on it with modifiers (overriding `7` also
changes `7(b9)` and `7b5`); call `load_default_qualities()` to restore the defaults.

```python
>>> from pychord import Chord, QualityManager
>>> Chord("C11").components()
['C', 'E', 'G', 'Bb', 'D', 'F']

>>> quality_manager = QualityManager()
>>> quality_manager.set_quality("11", ("1", "3", "5", "b7", "11"))
>>> Chord("C11").components()
['C', 'E', 'G', 'Bb', 'F']

>>> quality_manager.load_default_qualities()
```

### Inversions

Append `/N` to a chord name for its Nth inversion. You can also add a bass note after another slash.
`C6/9` is not an inversion, it is the same chord as `C69`.

```python
>>> Chord("C/1").components() # First inversion of C
['E', 'G', 'C']
>>> Chord("C/2").components() # Second inversion of C
['G', 'C', 'E']

>>> Chord("Cm7/3/F").components() # Third inversion of Cm7 over F
['F', 'Bb', 'C', 'Eb', 'G']
```

## Examples

- [pychord-midi.py](./examples/pychord-midi.py) - Create a MIDI file using PyChord and pretty_midi.

## Development

Development tools are declared as [dependency groups](https://packaging.python.org/en/latest/specifications/dependency-groups/) in `pyproject.toml` (requires pip 25.1 or later).

```sh
$ pip install -e . --group dev

# Run tests with coverage
$ coverage run -m unittest -v && coverage report

# Lint, format and type check
$ ruff check pychord test examples
$ ruff format --check pychord test examples
$ mypy pychord

# Build the documentation
$ pip install -r docs/requirements.txt
$ make -C docs html
```

## Links

- [PyPI](https://pypi.org/project/pychord/)
- [GitHub](https://github.com/yuma-m/pychord)
- [Documentation](https://pychord.readthedocs.io/en/latest/)

## Author

- [Yuma Mihira](https://yuma.cloud/)

## License

- MIT License

The logo is made from [Freepik](https://www.flaticon.com/authors/freepik).
