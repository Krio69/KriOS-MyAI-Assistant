"""End-of-speech tests with generated audio. The microphone is not used."""
import unittest
from unittest.mock import patch

import numpy as np

from voice import recorder

QUIET = 0.001
SPEECH = 0.08


class FakeStream:
    """Plays a list of (seconds, level) parts, then silence."""

    def __init__(self, parts):
        self.levels = []
        for seconds, level in parts:
            count = round(seconds / recorder.BLOCK_SECONDS)
            self.levels += [level] * count
        self.reads = 0

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size):
        level = (
            self.levels[self.reads]
            if self.reads < len(self.levels) else QUIET
        )
        self.reads += 1
        return np.full((size, 1), level, dtype="float32"), False


class RecordingTests(unittest.TestCase):
    def record(self, *parts, **options):
        stream = FakeStream(parts)
        with patch("sounddevice.InputStream", return_value=stream), \
                patch("soundfile.write") as write, \
                patch("builtins.print"):
            path = recorder.record_audio(**options)

        seconds = len(write.call_args.args[1]) / recorder.SAMPLE_RATE
        return path, seconds

    def test_stops_shortly_after_speech(self):
        path, seconds = self.record((1, QUIET), (1, SPEECH))
        self.assertIsNotNone(path)
        self.assertAlmostEqual(seconds, 3.2, delta=0.1)

    def test_short_pause_does_not_cut_off(self):
        _, seconds = self.record(
            (0.5, QUIET), (1, SPEECH), (0.8, QUIET), (1, SPEECH)
        )
        self.assertAlmostEqual(seconds, 4.5, delta=0.1)

    def test_long_command_is_not_cut_at_five_seconds(self):
        _, seconds = self.record((0.5, QUIET), (8, SPEECH))
        self.assertAlmostEqual(seconds, 9.7, delta=0.1)

    def test_silence_gives_up(self):
        path, seconds = self.record()
        self.assertIsNone(path)
        self.assertAlmostEqual(seconds, 5, delta=0.1)

    def test_click_is_not_speech(self):
        path, _ = self.record((1, QUIET), (0.03, 0.5))
        self.assertIsNone(path)

    def test_speaking_immediately_is_heard(self):
        path, seconds = self.record((1, SPEECH))
        self.assertIsNotNone(path)
        self.assertAlmostEqual(seconds, 2.2, delta=0.1)

    def test_background_noise_is_ignored(self):
        _, seconds = self.record((1, 0.008), (1, SPEECH), (10, 0.008))
        self.assertAlmostEqual(seconds, 3.2, delta=0.1)

    def test_recording_never_exceeds_maximum(self):
        _, seconds = self.record((0.5, QUIET), (30, SPEECH))
        self.assertAlmostEqual(seconds, 15, delta=0.1)

    def test_waits_through_long_silence_and_trims_it(self):
        path, seconds = self.record(
            (60, QUIET), (1, SPEECH), wait_for_speech=True
        )
        self.assertIsNotNone(path)
        # 0.5 s kept from before speech (including its first blocks),
        # then the speech and the 1.2 s pause.
        self.assertAlmostEqual(seconds, 2.6, delta=0.15)

    def test_maximum_counts_from_speech_while_waiting(self):
        _, seconds = self.record(
            (30, QUIET), (40, SPEECH), wait_for_speech=True
        )
        self.assertAlmostEqual(seconds, 15.4, delta=0.2)


if __name__ == "__main__":
    unittest.main()
