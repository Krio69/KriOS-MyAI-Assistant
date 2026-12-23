from commands.apps import (
    open_notepad,
    open_calculator,
    open_paint,
    open_downloads,
    open_documents,
    open_desktop,
)
from commands.system import current_time, current_date


def _folder_command(name, action, extra_aliases=()):
    spoken = name.lower()
    aliases = [
        f"{verb} {spoken}" for verb in ("open", "show", "launch", "start")
    ]

    return {
        "aliases": aliases + list(extra_aliases),
        "action": action,
        "response": f"Opening {name}.",
        "missing": f"I couldn't find your {name} folder.",
    }


COMMANDS = {
    "notepad": {
        "aliases": [
            "open notepad",
            "launch notepad",
            "start notepad",
        ],
        "action": open_notepad,
        "response": "Opening Notepad."
    },

    "calculator": {
        "aliases": [
            "open calculator",
            "launch calculator",
            "start calculator",
        ],
        "action": open_calculator,
        "response": "Opening Calculator."
    },

    "paint": {
        "aliases": [
            "open paint",
            "launch paint",
            "start paint",
        ],
        "action": open_paint,
        "response": "Opening Paint."
    },

    # The speech model sometimes hears "downloads" as "down loads".
    "downloads": _folder_command(
        "Downloads", open_downloads, ["open down loads", "show down loads"]
    ),
    "documents": _folder_command("Documents", open_documents),
    "desktop": _folder_command("Desktop", open_desktop),

    # "{result}" is replaced by whatever the action returns.
    "time": {
        "aliases": [
            "what time is it",
            "what is the time",
            "whats the time",
            "tell me the time",
        ],
        "action": current_time,
        "response": "The time is {result}."
    },

    "date": {
        "aliases": [
            "what is todays date",
            "whats todays date",
            "what is the date",
            "whats the date",
            "tell me the date",
        ],
        "action": current_date,
        "response": "Today is {result}."
    },
}