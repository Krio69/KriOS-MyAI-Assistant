"""Open development projects listed in data/projects.json in VS Code."""
import json
import os
import shutil
import subprocess
from functools import partial
from pathlib import Path

from core.logger import get_logger

logger = get_logger()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROJECTS_FILE = PROJECT_ROOT / "data" / "projects.json"
VERBS = ("open", "launch", "start")


def find_vscode():
    """Return the path of VS Code, or None if it can't be found."""
    launcher = shutil.which("code")

    if launcher:
        # "code" is a batch file in <install folder>\bin. Start Code.exe
        # directly so a folder name is never read by the command prompt.
        program = Path(launcher).parent.parent / "Code.exe"
        return str(program) if program.is_file() else None

    local = os.environ.get("LOCALAPPDATA", "")
    program = Path(local) / "Programs" / "Microsoft VS Code" / "Code.exe"
    return str(program) if program.is_file() else None


def resolve_folder(path):
    """Turn a path from projects.json into a full folder path."""
    folder = Path(os.path.expandvars(path)).expanduser()

    if not folder.is_absolute():
        folder = PROJECT_ROOT / folder

    return folder.resolve()


def open_project(path):
    folder = resolve_folder(path)

    if not folder.is_dir():
        raise FileNotFoundError(f"Project folder not found: {folder}")

    editor = find_vscode()

    if editor is None:
        raise FileNotFoundError("VS Code not found")

    environment = os.environ.copy()
    # If this variable is set, Code.exe runs as Node.js instead of an editor.
    environment.pop("ELECTRON_RUN_AS_NODE", None)

    subprocess.Popen([editor, str(folder)], env=environment)


def load_project_commands(projects_file=None):
    """Build one voice command for each project in the settings file.

    A missing or broken file never stops KriOS: it just means no projects.
    """
    projects_file = Path(projects_file or PROJECTS_FILE)

    try:
        projects = json.loads(projects_file.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        logger.error("Could not read {}: {}", projects_file, error)
        return {}

    if not isinstance(projects, dict):
        logger.error("{} must contain a JSON object", projects_file)
        return {}

    commands = {}

    for name, settings in projects.items():
        if not isinstance(settings, dict):
            logger.error("Project '{}' skipped: settings are invalid", name)
            continue

        path = settings.get("path")
        spoken_names = settings.get("aliases", [])

        if not isinstance(path, str) or not path.strip():
            logger.error("Project '{}' skipped: it has no path", name)
            continue

        if not isinstance(spoken_names, list):
            logger.error("Project '{}': aliases must be a list", name)
            spoken_names = []

        spoken_names = [name] + [a for a in spoken_names if isinstance(a, str)]

        # The word "project" is required, so a project can never take over
        # a command such as "open notepad".
        aliases = []
        for spoken in spoken_names:
            for verb in VERBS:
                aliases.append(f"{verb} {spoken} project")
                aliases.append(f"{verb} project {spoken}")

        commands[f"{name} project"] = {
            "aliases": aliases,
            "action": partial(open_project, path),
            "response": f"Opening the {name} project.",
            "missing": (
                f"I couldn't open the {name} project. "
                "Check its folder and that VS Code is installed."
            ),
        }

    return commands
