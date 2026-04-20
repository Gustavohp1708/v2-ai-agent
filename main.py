from rich import print

from app.agent.service import ask_assistant


def main():
    pergunta = "Como cancelar o plano de saúde??"
    print(ask_assistant(pergunta))


if __name__ == "__main__":
    main()
