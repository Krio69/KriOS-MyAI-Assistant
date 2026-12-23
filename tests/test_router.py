"""Command matching tests. No real applications are opened."""
import unittest
from unittest.mock import patch

from core.router import router


class RouterTests(unittest.TestCase):
    def setUp(self):
        popen = patch("subprocess.Popen")
        self.popen = popen.start()
        self.addCleanup(popen.stop)

    def assert_opens(self, text, program, response):
        self.popen.reset_mock()
        self.assertEqual(router.execute(text), response, text)
        self.popen.assert_called_once_with(program)

    def assert_nothing_opens(self, text, response=None):
        self.popen.reset_mock()
        self.assertEqual(router.execute(text), response, text)
        self.popen.assert_not_called()

    def test_every_original_phrase_still_works(self):
        apps = [
            ("notepad", "notepad.exe", "Opening Notepad."),
            ("calculator", "calc.exe", "Opening Calculator."),
            ("paint", "mspaint.exe", "Opening Paint."),
        ]
        for app, program, response in apps:
            for verb in ("open", "launch", "start"):
                self.assert_opens(f"{verb} {app}", program, response)

    def test_punctuation_capitals_and_filler_words(self):
        for text in (
            "Open Notepad.",
            "Open, notepad!",
            "Can you open the notepad, please?",
            "Please open up Notepad.",
        ):
            self.assert_opens(text, "notepad.exe", "Opening Notepad.")

    def test_negated_commands_are_refused(self):
        for text in (
            "Don't open notepad",
            "Don\u2019t open notepad.",
            "Do not open the notepad",
            "Never open notepad",
            "Please don't ever open notepad",
        ):
            self.assert_nothing_opens(text, "Okay, I won't.")

    def test_negation_applies_only_to_its_own_clause(self):
        self.assert_opens(
            "Don't open notepad, open calculator.",
            "calc.exe",
            "Opening Calculator.",
        )
        self.assert_opens(
            "Never mind. Open notepad.", "notepad.exe", "Opening Notepad."
        )

    def test_partial_words_do_not_match(self):
        for text in ("open paintbrush folder", "restart paint", "hello", ""):
            self.assert_nothing_opens(text)

    def test_missing_program_is_reported(self):
        self.popen.side_effect = FileNotFoundError
        self.assertEqual(
            router.execute("open paint"),
            "Paint isn't installed on this computer.",
        )

    def test_other_launch_error_is_reported(self):
        self.popen.side_effect = PermissionError
        self.assertEqual(
            router.execute("open paint"), "Sorry, I couldn't open Paint."
        )


if __name__ == "__main__":
    unittest.main()
