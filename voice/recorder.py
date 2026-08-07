import sounddevice as sd
import soundfile as sf
from pathlib import Path

SAMPLE_RATE = 16000
CHANNELS = 1
DURATION = 5

RECORDINGS_DIR = Path("recordings")
RECORDINGS_DIR.mkdir(exist_ok=True)


def record_audio(filename="input.wav"):
    filepath = RECORDINGS_DIR / filename

    print("🎤 Speak now...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
    )

    sd.wait()

    sf.write(filepath, audio, SAMPLE_RATE)

    print("✅ Recording saved:", filepath)

    return filepath