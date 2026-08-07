import subprocess
import os


def open_notepad():
    subprocess.Popen("notepad.exe")


def open_calculator():
    subprocess.Popen("calc.exe")


def open_paint():
    subprocess.Popen("mspaint.exe")


def open_explorer():
    subprocess.Popen("explorer.exe")


def open_cmd():
    subprocess.Popen("cmd.exe")


def open_task_manager():
    subprocess.Popen("taskmgr.exe")


def open_downloads():
    os.startfile(os.path.join(os.path.expanduser("~"), "Downloads"))


def open_documents():
    os.startfile(os.path.join(os.path.expanduser("~"), "Documents"))


def open_desktop():
    os.startfile(os.path.join(os.path.expanduser("~"), "Desktop"))