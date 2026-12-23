from collections import deque

import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path

from config import (
    MAX_RECORD_SECONDS,
    MIN_SPEECH_LEVEL,
    SILENCE_SECONDS,
    START_TIMEOUT_SECONDS,
)
from voice.endpoint import EndpointDetector, choose_threshold, loudness

SAMPLE_RATE = 16000
CHANNELS = 1
BLOCK_SECONDS = 0.03
BLOCK_SIZE = int(SAMPLE_RATE * BLOCK_SECONDS)
# Background noise is measured for this long before "Speak now" appears.
CALIBRATION_SECONDS = 0.3
# While waiting for speech, only this much recent audio is kept.
PRE_ROLL_SECONDS = 0.5

RECORDINGS_DIR = Path("recordings")
RECORDINGS_DIR.mkdir(exist_ok=True)


def record_audio(filename="input.wav", wait_for_speech=False):
    """Record until the speaker stops talking.

    With wait_for_speech=True it waits silently for as long as needed.
    Returns the path of the recording, or None if no speech was heard.
    """
    filepath = RECORDINGS_DIR / filename

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocksize=BLOCK_SIZE,
    ) as stream:
        def read_block():
            data, _overflowed = stream.read(BLOCK_SIZE)
            return data.copy()

        blocks = [
            read_block()
            for _ in range(round(CALIBRATION_SECONDS / BLOCK_SECONDS))
        ]
        levels = [loudness(block) for block in blocks]

        detector = EndpointDetector(
            threshold=choose_threshold(levels, MIN_SPEECH_LEVEL),
            block_seconds=BLOCK_SECONDS,
            silence_seconds=SILENCE_SECONDS,
            start_timeout=None if wait_for_speech else START_TIMEOUT_SECONDS,
            max_seconds=MAX_RECORD_SECONDS,
        )

        if not wait_for_speech:
            print("🎤 Speak now...")

        # The first blocks count too, in case the user started early.
        done = any([detector.feed(level) for level in levels])

        if wait_for_speech:
            # Drop old silence so memory use stays small during long waits.
            blocks = deque(
                blocks,
                maxlen=None if detector.heard_speech
                else round(PRE_ROLL_SECONDS / BLOCK_SECONDS),
            )

        while not done:
            block = read_block()

            if detector.heard_speech and getattr(blocks, "maxlen", None):
                blocks = deque(blocks)  # speech began: keep everything now

            blocks.append(block)
            done = detector.feed(loudness(block))

    sf.write(filepath, np.concatenate(list(blocks)), SAMPLE_RATE)

    if not detector.heard_speech:
        print(
            f"No speech heard (loudest {detector.peak:.4f}, "
            f"needed {detector.threshold:.4f})."
        )
        return None

    print("✅ Recording saved:", filepath)

    return filepath
