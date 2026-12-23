import sys

from core.assistant import Assistant


def main():
    assistant = Assistant()

    # "python main.py --once" handles a single command and exits.
    if "--once" in sys.argv[1:]:
        assistant.run_once()
    else:
        assistant.run()


if __name__ == "__main__":
    main()