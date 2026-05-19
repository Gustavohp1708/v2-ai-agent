import sys

from rich import print

from app.agent.service import ask_assistant
from app.server import run_server


def main():
    if len(sys.argv) > 1 and sys.argv[1].lower() == "serve":
        run_server()
        return

    pergunta = " ".join(sys.argv[1:]).strip() or ""
    print(ask_assistant(pergunta))


if __name__ == "__main__":
    main()
