"""Folder, project, time and date tests. Nothing is really opened."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from commands import projects
from core.router import router


class LauncherTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        self.projects_file = self.folder / "projects.json"

        self.popen = self.start_patch("subprocess.Popen")
        self.startfile = self.start_patch("os.startfile")
        self.start_patch(
            "commands.projects.PROJECTS_FILE", self.projects_file
        )
        self.editor = self.start_patch("commands.projects.find_vscode")
        self.editor.return_value = "Code.exe"

        self.write_projects({
            "website": {"path": str(self.folder), "aliases": ["web site"]},
        })

    def start_patch(self, target, *args):
        patcher = patch(target, *args)
        mock = patcher.start()
        self.addCleanup(patcher.stop)
        return mock

    def write_projects(self, data):
        text = data if isinstance(data, str) else json.dumps(data)
        self.projects_file.write_text(text, encoding="utf-8")

    def assert_project_opens(self, text):
        self.popen.reset_mock()
        self.assertEqual(
            router.execute(text), "Opening the website project.", text
        )
        self.assertEqual(
            self.popen.call_args.args[0], ["Code.exe", str(self.folder)]
        )

    def test_folders(self):
        for text, name in (
            ("Open downloads.", "Downloads"),
            ("Open down loads.", "Downloads"),
            ("Open my Documents folder", "Documents"),
            ("Show desktop", "Desktop"),
        ):
            self.startfile.reset_mock()
            self.assertEqual(router.execute(text), f"Opening {name}.", text)
            self.assertEqual(
                Path(self.startfile.call_args.args[0]).name, name
            )

    def test_missing_folder_is_reported(self):
        self.startfile.side_effect = FileNotFoundError
        self.assertEqual(
            router.execute("open desktop"),
            "I couldn't find your Desktop folder.",
        )

    def test_negated_folder_command(self):
        self.assertEqual(
            router.execute("Don't open downloads"), "Okay, I won't."
        )
        self.startfile.assert_not_called()

    def test_project_phrases(self):
        for text in (
            "Open website project.",
            "Open my web site project",
            "Launch the project website",
        ):
            self.assert_project_opens(text)

    def test_project_named_like_an_app_does_not_take_it_over(self):
        self.write_projects({"notepad": {"path": str(self.folder)}})

        router.execute("open notepad")
        self.popen.assert_called_once_with("notepad.exe")

        self.assertEqual(
            router.execute("open notepad project"),
            "Opening the notepad project.",
        )

    def test_missing_project_folder_is_reported(self):
        self.write_projects({"old": {"path": str(self.folder / "gone")}})
        self.assertIn("couldn't open the old project",
                      router.execute("open old project"))
        self.popen.assert_not_called()

    def test_missing_vscode_is_reported(self):
        self.editor.return_value = None
        self.assertIn("couldn't open the website project",
                      router.execute("open website project"))
        self.popen.assert_not_called()

    def test_bad_settings_do_not_break_other_commands(self):
        for data in (
            "{not json",
            "[]",
            {"a": "text", "b": {}, "c": {"path": 5}},
        ):
            self.write_projects(data)
            self.assertEqual(projects.load_project_commands(), {}, data)
            self.assertEqual(
                router.execute("open calculator"), "Opening Calculator."
            )

    def test_no_settings_file(self):
        self.projects_file.unlink()
        self.assertIsNone(router.execute("open website project"))

    def test_time_and_date(self):
        self.assertRegex(
            router.execute("What time is it?"),
            r"^The time is \d\d:\d\d [AP]M\.$",
        )
        self.assertRegex(
            router.execute("What is today's date?"),
            r"^Today is \d\d \w+ \d{4}\.$",
        )


if __name__ == "__main__":
    unittest.main()
