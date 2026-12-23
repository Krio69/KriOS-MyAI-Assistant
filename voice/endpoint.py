"""Decide when the speaker has finished, using only how loud the audio is."""
import numpy as np

# Speech must be this many times louder than the background noise.
NOISE_MULTIPLIER = 3
# A noisy start (or talking early) must not push the threshold out of reach.
MAX_THRESHOLD = 0.04
# This many loud blocks in a row count as speech, so a click is ignored.
BLOCKS_TO_START = 3
# Speech gets quieter at the end of words, so continuing is easier than starting.
CONTINUE_RATIO = 0.6


def loudness(block):
    """Root-mean-square level of a block of audio samples."""
    return float(np.sqrt(np.mean(np.square(block))))


def choose_threshold(noise_levels, minimum):
    """Pick the speech threshold from a short sample of background noise."""
    noise = float(np.percentile(noise_levels, 20))
    return min(max(noise * NOISE_MULTIPLIER, minimum), MAX_THRESHOLD)


class EndpointDetector:
    def __init__(self, threshold, block_seconds, silence_seconds,
                 start_timeout, max_seconds):
        self.threshold = threshold
        self.silence_blocks = round(silence_seconds / block_seconds)
        # None means: wait for speech as long as it takes.
        self.timeout_blocks = (
            None if start_timeout is None
            else round(start_timeout / block_seconds)
        )
        self.max_blocks = round(max_seconds / block_seconds)

        self.heard_speech = False
        self.peak = 0.0
        self.blocks = 0
        self.speech_start = 0
        self.loud_in_a_row = 0
        self.quiet_in_a_row = 0

    def feed(self, level):
        """Take the level of the next block. Return True to stop recording."""
        self.blocks += 1
        self.peak = max(self.peak, level)

        if not self.heard_speech:
            if level >= self.threshold:
                self.loud_in_a_row += 1
            else:
                self.loud_in_a_row = 0

            self.heard_speech = self.loud_in_a_row >= BLOCKS_TO_START

            if self.timeout_blocks is None:
                # The maximum length is counted from when speech begins.
                self.speech_start = self.blocks
                return False

            if not self.heard_speech and self.blocks >= self.timeout_blocks:
                return True
        elif level >= self.threshold * CONTINUE_RATIO:
            self.quiet_in_a_row = 0
        else:
            self.quiet_in_a_row += 1

            if self.quiet_in_a_row >= self.silence_blocks:
                return True

        return self.blocks - self.speech_start >= self.max_blocks
