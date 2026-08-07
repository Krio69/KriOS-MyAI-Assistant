from faster_whisper import WhisperModel
from pathlib import Path


class Transcriber:
    def __init__(self):
        print("Loading Whisper model (first run may take a minute)...")

        self.model = WhisperModel(
            "tiny.en",
            device="cpu",
            compute_type="int8"
        )

        print("✅ Whisper model loaded!")

    def transcribe(self, audio_path: str):

        segments, info = self.model.transcribe(
            audio_path,
            beam_size=5
        )

        text = ""

        for segment in segments:
            text += segment.text + " "

        return text.strip()


transcriber = Transcriber()