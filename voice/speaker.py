from pyttsx3.engine import Engine


class Speaker:
    RATE = 180
    VOLUME = 1.0

    def speak(self, text):
        print(f"KriOS: {text}")

        # A new engine each time: on Windows a reused pyttsx3 engine cuts off
        # everything after the first sentence.
        engine = Engine()
        engine.setProperty("rate", self.RATE)
        engine.setProperty("volume", self.VOLUME)
        engine.say(text)
        engine.runAndWait()


speaker = Speaker()
