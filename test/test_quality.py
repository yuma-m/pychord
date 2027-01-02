import threading
import time
import unittest
from unittest import mock

from pychord import Chord, QualityManager, find_chords_from_notes


class TestQuality(unittest.TestCase):
    def setUp(self):
        self.quality_manager = QualityManager()

    def test_eq(self):
        q1 = self.quality_manager.get_quality("m7-5")
        q2 = self.quality_manager.get_quality("m7-5")
        self.assertEqual(q1, q2)

    def test_eq_alias_maj9(self):
        q1 = self.quality_manager.get_quality("M9")
        q2 = self.quality_manager.get_quality("maj9")
        self.assertEqual(q1, q2)

    def test_eq_alias_m7b5(self):
        q1 = self.quality_manager.get_quality("m7-5")
        q2 = self.quality_manager.get_quality("m7b5")
        self.assertEqual(q1, q2)

    def test_eq_alias_min(self):
        q1 = self.quality_manager.get_quality("m")
        q2 = self.quality_manager.get_quality("min")
        q3 = self.quality_manager.get_quality("-")
        self.assertEqual(q1, q2)
        self.assertEqual(q1, q3)

    def test_invalid_eq(self):
        q = self.quality_manager.get_quality("m7")
        with self.assertRaises(TypeError):
            print(q == 0)

    def subtest_quality_synonym(self, a, b):
        with self.subTest(msg=f"{a}_has_{b}_synonym"):
            a_quality = self.quality_manager.get_quality(a)
            b_quality = self.quality_manager.get_quality(b)
            self.assertEqual(a_quality, b_quality)

    def test_maj_synonyms(self):
        for q in self.quality_manager.get_qualities():
            if q in ["M", "maj"]:
                continue
            if "maj" in q:
                self.subtest_quality_synonym(q, q.replace("maj", "M"))
            elif "M" in q:
                self.subtest_quality_synonym(q, q.replace("M", "maj"))

    def test_properties(self):
        q = self.quality_manager.get_quality("m")
        self.assertEqual(str(q), "m")
        self.assertEqual(q.intervals, ["1", "b3", "5"])
        self.assertEqual(q.quality, "m")


class TestQualityManager(unittest.TestCase):
    def test_singleton(self):
        quality_manager = QualityManager()
        quality_manager2 = QualityManager()
        self.assertIs(quality_manager, quality_manager2)


class TestQualityManagerThreadSafety(unittest.TestCase):
    NUM_THREADS = 8

    def setUp(self):
        self._original_instance = QualityManager._instance
        QualityManager._instance = None

    def tearDown(self):
        QualityManager._instance = self._original_instance

    def _create_concurrently(self):
        barrier = threading.Barrier(self.NUM_THREADS)
        results = [None] * self.NUM_THREADS

        def worker(i):
            barrier.wait()
            results[i] = QualityManager()

        threads = [
            threading.Thread(target=worker, args=(i,)) for i in range(self.NUM_THREADS)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        return results

    def test_concurrent_creation_returns_single_instance(self):
        original_load = QualityManager.load_default_qualities

        def slow_load(self):
            time.sleep(0.05)
            original_load(self)

        with mock.patch.object(
            QualityManager,
            "load_default_qualities",
            autospec=True,
            side_effect=slow_load,
        ) as load_mock:
            results = self._create_concurrently()

        first = results[0]
        self.assertIsNotNone(first)
        for qm in results:
            self.assertIs(qm, first)
        self.assertEqual(load_mock.call_count, 1)

    def test_instance_published_only_after_loading(self):
        original_load = QualityManager.load_default_qualities
        published_during_load = []

        def recording_load(self):
            published_during_load.append(QualityManager._instance is not None)
            time.sleep(0.05)
            original_load(self)

        with mock.patch.object(
            QualityManager,
            "load_default_qualities",
            autospec=True,
            side_effect=recording_load,
        ):
            results = self._create_concurrently()

        self.assertNotIn(True, published_during_load)
        for qm in results:
            self.assertIn("m7", qm.get_qualities())


class TestOverwriteQuality(unittest.TestCase):
    def setUp(self):
        self.quality_manager = QualityManager()

    def tearDown(self):
        self.quality_manager.load_default_qualities()

    def test_overwrite(self):
        # Remove the 9th from the "11" quality before building a chord.
        self.quality_manager.set_quality("11", ("1", "3", "5", "b7", "11"))
        chord = Chord("C11")
        self.assertEqual(chord.components(), ["C", "E", "G", "Bb", "F"])

    def test_find_from_components(self):
        # Remove the 9th from the "11" quality then lookup a chord.
        self.quality_manager.set_quality("11", ("1", "3", "5", "b7", "11"))
        chords = find_chords_from_notes(["C", "E", "G", "Bb", "F"])
        self.assertEqual(chords, [Chord("C11")])

    def test_keep_existing_chord(self):
        # Remove the 9th from the "11" quality after building a chord.
        chord = Chord("C11")
        self.quality_manager.set_quality("11", ("1", "3", "5", "b7", "11"))
        self.assertEqual(chord.components(), ["C", "E", "G", "Bb", "D", "F"])

    def test_slash_bass_matches_all_components(self):
        self.quality_manager.set_quality("8", ("1", "8"))
        chord = Chord("Db8/C#")
        self.assertEqual(chord.components(), ["C#"])
        self.assertEqual(chord.components(visible=False), [1])
        self.assertEqual(chord.components_with_pitch(4), ["C#4"])

    def test_name_with_slash(self):
        self.quality_manager.set_quality("7/13", ("1", "3", "b7", "13"))
        self.assertEqual(Chord("C7/13").components(), ["C", "E", "Bb", "A"])
        self.assertEqual(Chord("C7/13/1").components(), ["E", "Bb", "A", "C"])
        self.assertEqual(Chord("C7/1").components(), ["E", "G", "Bb", "C"])

    def test_invalid_interval(self):
        for interval in ["", "x", "0", "b", "3b", "b3x", "3\n"]:
            with self.subTest(interval=interval):
                with self.assertRaises(ValueError) as cm:
                    self.quality_manager.set_quality("11", ("1", "3", interval))
                self.assertEqual(str(cm.exception), f"Invalid interval {interval}")
                # The existing quality must be left untouched.
                self.assertEqual(
                    Chord("C11").components(), ["C", "E", "G", "Bb", "D", "F"]
                )


class TestIterateQualities(unittest.TestCase):
    def setUp(self):
        self.quality_manager = QualityManager()

    def tearDown(self):
        self.quality_manager.load_default_qualities()

    def test_iterate_qualities(self):
        assert "m" in self.quality_manager.get_qualities()

    def test_immutable_qualities(self):
        qualities = self.quality_manager.get_qualities()
        assert "testquality" not in qualities
        qualities["testquality"] = qualities["m"]
        qualities = self.quality_manager.get_qualities()
        assert "testquality" not in qualities

    def test_iterate_added_qualities(self):
        self.quality_manager.set_quality("testquality", ("1",))
        qualities = self.quality_manager.get_qualities()
        assert "testquality" in qualities

    def test_legacy_qualities(self):
        qualities = self.quality_manager.get_qualities()
        for name in ["omit5", "m7b5", "7(b9)", "13#11"]:
            with self.subTest(name=name):
                self.assertEqual(qualities[name].quality, name)
                self.assertEqual(
                    qualities[name].intervals,
                    self.quality_manager.get_quality(name).intervals,
                )

    def test_legacy_qualities_follow_base_override(self):
        self.quality_manager.set_quality("7", ("1", "3", "5", "bb7"))
        qualities = self.quality_manager.get_qualities()
        self.assertEqual(qualities["7b5"].intervals, ["1", "3", "b5", "bb7"])

    def test_legacy_quality_overridden(self):
        self.quality_manager.set_quality("m7b5", ("1", "b3", "b5"))
        qualities = self.quality_manager.get_qualities()
        self.assertEqual(qualities["m7b5"].intervals, ["1", "b3", "b5"])

    def test_legacy_quality_unparsable_after_override(self):
        self.quality_manager.set_quality("", ("1", "3"))
        qualities = self.quality_manager.get_qualities()
        self.assertNotIn("omit5", qualities)
        self.assertIn("m(omit5)", qualities)


class TestRecognizedQualities(unittest.TestCase):
    def setUp(self):
        self.quality_manager = QualityManager()

    def tearDown(self):
        self.quality_manager.load_default_qualities()

    def test_includes_table(self):
        qualities = self.quality_manager.get_recognized_qualities()
        for name in self.quality_manager._qualities:
            with self.subTest(name=name):
                self.assertIn(name, qualities)

    def test_excludes_legacy_qualities(self):
        qualities = self.quality_manager.get_recognized_qualities()
        self.assertNotIn("m7b5", qualities)
        self.assertNotIn("7(b9)", qualities)

    def test_includes_omissions(self):
        qualities = self.quality_manager.get_recognized_qualities()
        for name, intervals in [
            ("7(no5)", ["1", "3", "b7"]),
            ("9(no5)", ["1", "3", "b7", "9"]),
            ("7(no3)", ["1", "5", "b7"]),
        ]:
            with self.subTest(name=name):
                self.assertEqual(qualities[name].intervals, intervals)

    def test_excludes_unsupported_omissions(self):
        qualities = self.quality_manager.get_recognized_qualities()
        for name in ["6(no5)", "9(no3)", "7sus4(no3)"]:
            with self.subTest(name=name):
                self.assertNotIn(name, qualities)

    def test_follows_added_qualities(self):
        self.quality_manager.set_quality("7alt", ("1", "3", "b5", "b7", "#9"))
        qualities = self.quality_manager.get_recognized_qualities()
        self.assertIn("7alt", qualities)
        self.assertEqual(qualities["7alt(no5)"].intervals, ["1", "3", "b7", "#9"])

    def test_prefers_table_over_parsing(self):
        self.quality_manager.set_quality("7(no5)", ("1", "3", "b7", "9"))
        qualities = self.quality_manager.get_recognized_qualities()
        self.assertEqual(qualities["7(no5)"].intervals, ["1", "3", "b7", "9"])


class TestQualityModifiers(unittest.TestCase):
    def setUp(self):
        self.quality_manager = QualityManager()

    def tearDown(self):
        self.quality_manager.load_default_qualities()

    def test_intervals(self):
        for name, expected in [
            ("7(b9,#11)", ["1", "3", "5", "b7", "b9", "#11"]),
            ("7(b9)(13)", ["1", "3", "5", "b7", "b9", "13"]),
            ("7(b9,#9)", ["1", "3", "5", "b7", "b9", "#9"]),
            ("m7(9)", ["1", "b3", "5", "b7", "9"]),
            ("m7(9,11)", ["1", "b3", "5", "b7", "9", "11"]),
            ("6(9)", ["1", "3", "5", "6", "9"]),
            ("m7b9", ["1", "b3", "5", "b7", "b9"]),
            ("9#11b13", ["1", "3", "5", "b7", "9", "#11", "b13"]),
            ("maj7(#11)", ["1", "3", "5", "7", "#11"]),
            ("7(b5)", ["1", "3", "b5", "b7"]),
            ("13(b9)", ["1", "3", "5", "b7", "b9", "11", "13"]),
            ("9(9)", ["1", "3", "5", "b7", "9"]),
            ("7(b9)b9", ["1", "3", "5", "b7", "b9"]),
            ("madd11", ["1", "b3", "5", "11"]),
            ("sus2add4", ["1", "2", "4", "5"]),
            ("maj7add#11", ["1", "3", "5", "7", "#11"]),
            ("7sus4(b9)", ["1", "4", "5", "b7", "b9"]),
            ("no3", ["1", "5"]),
            ("(no3)", ["1", "5"]),
            ("m7(omit5)", ["1", "b3", "b7"]),
            ("9(no3)", ["1", "5", "b7", "9"]),
            ("7b9(no5)", ["1", "3", "b7", "b9"]),
            ("(b5)b9", ["1", "3", "b5", "b9"]),
            ("dim(#5)", ["1", "b3", "#5"]),
            ("aug(b5)", ["1", "3", "b5"]),
            ("7b5#5", ["1", "3", "b5", "#5", "b7"]),
            ("Madd11", ["1", "3", "5", "11"]),
            ("M(9)", ["1", "3", "5", "9"]),
            ("7(b9, #11)", ["1", "3", "5", "b7", "b9", "#11"]),
        ]:
            with self.subTest(name=name):
                q = self.quality_manager.get_quality(name)
                self.assertEqual(q.quality, name)
                self.assertEqual(q.intervals, expected)

    def test_eq_spellings(self):
        for names in [
            ("7-9", "7b9", "7(b9)"),
            ("7b9#11", "7(b9,#11)", "7(b9)(#11)", "7b9(#11)"),
            ("m7-5", "m7b5", "m7(b5)"),
            ("69", "6(9)", "6add9"),
            ("no5", "omit5", "(no5)"),
        ]:
            with self.subTest(names=names):
                first = self.quality_manager.get_quality(names[0])
                for name in names[1:]:
                    self.assertEqual(first, self.quality_manager.get_quality(name))

    def test_order_independent(self):
        for a, b in [
            ("7(9,b9)", "7(b9,9)"),
            ("7(no5,b5)", "7(b5,no5)"),
            ("13(no11,#11)", "13(#11,no11)"),
        ]:
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    self.quality_manager.get_quality(a).intervals,
                    self.quality_manager.get_quality(b).intervals,
                )

    def test_inversion(self):
        q = self.quality_manager.get_quality("7(b9)", inversion=1)
        self.assertEqual(q.intervals, ["3", "5", "b7", "b9", "15"])

    def test_custom_base(self):
        self.quality_manager.set_quality("m7", ("1", "b3", "b7"))
        q = self.quality_manager.get_quality("m7(9)")
        self.assertEqual(q.intervals, ["1", "b3", "b7", "9"])

    def test_custom_quality_takes_precedence(self):
        self.quality_manager.set_quality("7(b9)", ("1", "3", "b7", "b9"))
        q = self.quality_manager.get_quality("7(b9)")
        self.assertEqual(q.intervals, ["1", "3", "b7", "b9"])

    def test_unknown(self):
        for name in [
            "7(foo)",
            "7(",
            "7()",
            "7(b9,)",
            "7(5)",
            "79",
            "b9",
            "#11",
            "7add",
            "7add3",
            "7no",
            "foo(b9)",
        ]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError) as cm:
                    self.quality_manager.get_quality(name)
                self.assertEqual(str(cm.exception), f"Unknown quality: {name}")

    def test_too_few_notes(self):
        for name in ["5(no5)", "7(no3,no5,no7)"]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError) as cm:
                    self.quality_manager.get_quality(name)
                self.assertEqual(
                    str(cm.exception), "A quality needs at least two notes"
                )

    def test_invalid_omit(self):
        for name, degree in [("7(no9)", "9"), ("7(no1)", "1"), ("omit7", "7")]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError) as cm:
                    self.quality_manager.get_quality(name)
                self.assertEqual(str(cm.exception), f"Cannot omit degree {degree}")
