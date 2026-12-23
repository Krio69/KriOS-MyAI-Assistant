from voice.recorder import record_audio
from voice.transcriber import transcriber
from voice.speaker import speaker
from core.router import router


class Assistant:
    def __init__(self, name="KriOS"):
        self.name = name

    def listen(self):
        audio_path = record_audio()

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