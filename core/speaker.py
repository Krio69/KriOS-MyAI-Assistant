import pyttsx3

class Speaker:
    def __init__(self):
        self.engine = pyttsx3.init()

        self.engine.setProperty("rate", 180)
        self.engine.setProperty("volume", 1.0)

    def speak(self, text: str):
        print(f"KriOS: {text}")
        self.engine.say(text)
        self.engine.runAndWait()


speaker = Speaker()