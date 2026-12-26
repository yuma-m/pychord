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
