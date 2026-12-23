import re

from commands.projects import load_project_commands
from commands.registry import COMMANDS
from core.logger import get_logger

logger = get_logger()

# Words that can be ignored: "open the calculator" means "open calculator".
FILLER_WORDS = {"a", "an", "the", "please", "up", "my"}

# Words that mean "do not do this" when they come before a command.
NEGATIONS = {"dont", "never", "not"}


def _tokenize(text):
    """Split text into (word, clause_number) pairs.

    Punctuation is removed. The clause number lets "don't" affect only the
    part of the sentence it belongs to.
    """
    text = text.lower().replace("'", "").replace("\u2019", "")
    tokens = []

    for clause_number, clause in enumerate(re.split(r"[.!?;,]", text)):
        for word in re.findall(r"\w+", clause):
            if word not in FILLER_WORDS:
                tokens.append((word, clause_number))

    return tokens


def _find_alias(tokens, alias):
    """Yield every position where the whole words of the alias appear."""
    words = [word for word, _ in _tokenize(alias)]
    spoken = [word for word, _ in tokens]

    for start in range(len(spoken) - len(words) + 1):
        if spoken[start:start + len(words)] == words:
            yield start


def _is_negated(tokens, start):
    """True if a negation comes before position `start` in the same clause."""
    clause_number = tokens[start][1]

    return any(
        word in NEGATIONS and clause == clause_number
        for word, clause in tokens[:start]
    )


class Router:
    def execute(self, text):
        tokens = _tokenize(text)
        refused = False
        # Read on each call, so edits to projects.json apply immediately.
        commands = {**load_project_commands(), **COMMANDS}

        for name, command in commands.items():
            for alias in command["aliases"]:
                for start in _find_alias(tokens, alias):
                    if _is_negated(tokens, start):
                        refused = True
                        continue

                    return self._run(name, command)

        if refused:
            return "Okay, I won't."

        return None

    def _run(self, name, command):
        """Run a command and always return something KriOS can say."""
        app = name.replace("_", " ").title()

        try:
            result = command["action"]()
        except FileNotFoundError as error:
            logger.error("Command '{}' failed: not found {}", name, error)
            return command.get(
                "missing", f"{app} isn't installed on this computer."
            )
        except OSError as error:
            logger.error("Command '{}' failed: {}", name, error)
            return f"Sorry, I couldn't open {app}."

        return command["response"].replace("{result}", str(result))


router = Router()
