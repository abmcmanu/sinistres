import os

from langchain_ollama import ChatOllama
from llama_index.embeddings.ollama import OllamaEmbedding

from sinistres.agent import creer_agent
from sinistres.rag import creer_index


def main():
    nom = os.getenv("MODELE", "qwen2.5:7b")
    modele = ChatOllama(model=nom, reasoning=False, temperature=0)
    # ie : need to be refactoring , extend user session
    index = creer_index(OllamaEmbedding(model_name="bge-m3"))
    agent = creer_agent(modele, client_id="U1", index=index)  # client fictif connecté
    question = input("Votre question : ")
    resultat = agent.invoke({"messages": [{"role": "user", "content": question}]})
    for message in resultat["messages"]:
        message.pretty_print()


if __name__ == "__main__":
    main()
