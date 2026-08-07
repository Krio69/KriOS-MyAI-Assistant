from commands.registry import COMMANDS


class Router:
    def execute(self, text):
        text = text.lower()

        for command in COMMANDS.values():
            for alias in command["aliases"]:
                if alias in text:
                    command["action"]()
                    return command["response"]

        return None


router = Router()