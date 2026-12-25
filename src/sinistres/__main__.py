import os

from langchain_ollama import ChatOllama

from sinistres.agent import creer_agent


def main():
    nom = os.getenv("MODELE", "qwen3:4b")
    modele = ChatOllama(model=nom, reasoning=False, temperature=0)
    # ie : need to be refactoring , extend user session
    agent = creer_agent(modele, client_id="U1")  # client fictif connecté
    question = input("Votre question : ")
    resultat = agent.invoke({"messages": [{"role": "user", "content": question}]})
    for message in resultat["messages"]:
        message.pretty_print()


if __name__ == "__main__":
    main()
