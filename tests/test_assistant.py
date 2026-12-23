"""Assistant flow tests with the microphone, Whisper and voice replaced."""
import sys
import unittest
from unittest.mock import MagicMock, patch


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.recorder = MagicMock()
        self.transcriber = MagicMock()
        self.speaker = MagicMock()

        modules = patch.dict(sys.modules, {
            "voice.recorder": self.recorder,
            "voice.transcriber": self.transcriber,
            "voice.speaker": self.speaker,
        })
        modules.start()
        self.addCleanup(modules.stop)

        popen = patch("subprocess.Popen")
        self.popen = popen.start()
        self.addCleanup(popen.stop)

        sys.modules.pop("core.assistant", None)
        from core.assistant import Assistant
        self.assistant = Assistant()

    def run_with_speech(self, text):
        self.transcriber.transcriber.transcribe.return_value = text
        with patch("builtins.print"):
            self.assistant.run_once()

    def test_command_is_run_and_answered(self):
        self.run_with_speech("Open calculator.")

        self.popen.assert_called_once_with("calc.exe")
        self.speaker.speaker.speak.assert_called_once_with(
            "Opening Calculator."
        )

    def test_unknown_speech_is_repeated_back(self):
        self.run_with_speech("hello")

        self.popen.assert_not_called()
        self.speaker.speaker.speak.assert_called_once_with("I heard: hello")

    def test_silence_is_not_transcribed(self):
        self.recorder.record_audio.return_value = None

        with patch("builtins.print"):
            self.assistant.run_once()

        self.transcriber.transcriber.transcribe.assert_not_called()
        self.speaker.speaker.speak.assert_called_once_with(
            "I didn't hear anything."
        )


if __name__ == "__main__":
    unittest.main()
