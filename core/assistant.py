import re

from voice.recorder import record_audio
from voice.transcriber import transcriber
from voice.speaker import speaker
from core.router import router
from core.logger import get_logger

logger = get_logger()

# Saying one of these, and nothing else, ends continuous listening.
EXIT_PHRASES = {
    "goodbye", "good bye", "bye", "bye bye", "exit", "stop listening",
}
# How the speech model tends to hear the assistant's name.
NAME_SPELLINGS = {"krios", "creos", "cryos", "kryos", "crios", "kreos"}
# Give up after this many failures in a row, such as an unplugged microphone.
MAX_FAILURES = 3


def is_exit_phrase(text):
    words = [
        word for word in re.findall(r"[a-z]+", text.lower())
        if word not in NAME_SPELLINGS
    ]
    return " ".join(words) in EXIT_PHRASES


class Assistant:
    def __init__(self, name="KriOS"):
        self.name = name

    def listen(self, wait_for_speech=False):
        audio_path = record_audio(wait_for_speech=wait_for_speech)

        if audio_path is None:
            return ""

        text = transcriber.transcribe(audio_path)
        return text

    def speak(self, text):
        speaker.speak(text)

    def run_once(self):
        print(f"\n🎤 Speak to {self.name}...")

        text = self.listen()

        if not text:
            self.speak("I didn't hear anything.")
            return

        print(f"\nYou said: {text}")

        response = router.execute(text)

        if response:
            self.speak(response)
        else:
            self.speak(f"I heard: {text}")

    def run(self):
        """Keep listening for commands until told to stop."""
        print(f"\n{self.name} is listening. Say 'goodbye' or press Ctrl+C "
              "to stop.")
        failures = 0

        try:
            while failures < MAX_FAILURES:
                try:
                    if not self._handle_next_command():
                        return
                    failures = 0
                except Exception:
                    failures += 1
                    logger.exception("Could not handle a command")

            print(f"{self.name} stopped after repeated errors.")
        except KeyboardInterrupt:
            print(f"\n{self.name} stopped.")

    def _handle_next_command(self):
        """Handle one spoken command. Return False to stop listening."""
        print("\n🎤 Listening...")
        text = self.listen(wait_for_speech=True)

        if not text:
            return True

        print(f"You said: {text}")

        if is_exit_phrase(text):
            self.speak("Goodbye.")
            return False

        response = router.execute(text)

        if response:
            self.speak(response)
        else:
            # Stay quiet, so background talk doesn't make KriOS chatter.
            print("(Not a command.)")

        return True
