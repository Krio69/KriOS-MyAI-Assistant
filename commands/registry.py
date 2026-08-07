from commands.apps import (
    open_notepad,
    open_calculator,
    open_paint,
)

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
}