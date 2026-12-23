# KriOS
Your Personal AI Operating System

A voice-controlled desktop assistant for Windows. Current version: 0.2.0.

## What works today

KriOS records 5 seconds of speech, turns it into text, runs a matching command,
answers out loud and then exits.

| Say | Result |
|---|---|
| "open notepad" | Opens Notepad |
| "open calculator" | Opens Calculator |
| "open paint" | Opens Paint, or says it isn't installed |
| "open downloads", "open documents", "open desktop" | Opens that folder |
| "open KriOS project" | Opens the project folder in VS Code |
| "what time is it" | Says the time |
| "what is today's date" | Says the date |

"launch" and "start" work in place of "open". Punctuation and words such as
"the" and "please" are ignored. "Don't open notepad" does nothing.

## Installation

Requires Windows 10/11 and Python 3.13. Run in PowerShell, inside the project
folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The first run downloads the `tiny.en` speech model, so it needs internet.

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

## Tests

Automated tests (no microphone, sound or applications are used):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Manual hardware checks:

```powershell
.\.venv\Scripts\python.exe test_recorder.py     # records 5 seconds
.\.venv\Scripts\python.exe test_transcriber.py  # transcribes that recording
.\.venv\Scripts\python.exe test_speaker.py      # speaks a sentence
```

## Configuration

Command phrases are listed in `commands/registry.py`.

### Your projects

Projects are listed in `data/projects.json`. Git ignores this file, so your
folder paths stay on your computer. On a new computer, create it from the
example:

```powershell
Copy-Item data\projects.example.json data\projects.json
```

Add one entry per project, separated by commas:

```json
{
    "KriOS": {
        "path": ".",
        "aliases": ["creos", "cryos"]
    },
    "website": {
        "path": "C:/Users/YourName/code/website",
        "aliases": ["web site", "portfolio"]
    }
}
```

- Use `/` in paths, not `\`.
- A relative path such as `.` starts at the KriOS folder.
- `aliases` are other names to listen for, including the way the speech model
  mishears a name. Run `main.py` and read the "You said:" line to find them.
- Say "open website project". The word "project" is required.
- VS Code must be installed.

## Known limitations

- English only.
- One command per run; no wake word or continuous listening.
- Recording always lasts 5 seconds.

## Planned

- Project terminals and custom project workflows
- AI Brain
- Computer Vision
- Memory
- Plugin System

## Author

Kripesh Bhele
