"""Lancer : PYTHONPATH=src python -m sinistres.parcours"""
import os
import uuid

from langchain_ollama import ChatOllama
from langgraph.types import Command
from llama_index.embeddings.ollama import OllamaEmbedding

from sinistres.fiche import formater
from sinistres.graphe import Demande, Proposition, construire_graphe
from sinistres.rag import creer_index
from sinistres.suivi import avis_presente, avis_valide, ouvrir_journal


def creer_fonctions(modele):
    """Les deux étapes confiées au LLM."""
    lecteur = modele.with_structured_output(Demande)
    redacteur = modele.with_structured_output(Proposition)

    def extraire(message):
        return lecteur.invoke(
            "Extrais le numéro de contrat et les pièces que l'assuré dit avoir. "
            f"N'invente rien.\n\nMessage : {message}"
        )

    def rediger(message, clauses):
        textes = "\n".join(f"{c['article']} : {c['texte']}" for c in clauses)
        return redacteur.invoke(
            "Donne un avis à un gestionnaire, uniquement d'après ces articles.\n"
            "Choix de l'avis :\n"
            "- couvert_a_confirmer : l'événement décrit correspond à un article qui couvre, "
            "et rien dans le message n'indique une exclusion.\n"
            "- exclusion_possible : le message mentionne une cause citée dans une exclusion.\n"
            "- incertain : aucun article ne correspond.\n"
            "Cite seulement les articles utiles à cette situation, au format 'Article 1'. "
            "Explique en deux phrases.\n\n"
            f"{textes}\n\nSituation : {message}"
        )

    return extraire, rediger


def main():
    modele = ChatOllama(model=os.getenv("MODELE", "qwen2.5:7b"), temperature=0)
    extraire, rediger = creer_fonctions(modele)

    index = creer_index(OllamaEmbedding(model_name="bge-m3"))
    graphe = construire_graphe(extraire, rediger, index, client_id="U1")
    print("Décrivez votre sinistre. Exemple : Contrat C001, fuite sous mon évier.")
    message = ""
    while True:
        message = f"{message} {input('Assuré : ')}".strip()
        config = {"configurable": {"thread_id": str(uuid.uuid4())}}
        etat = graphe.invoke({"message": message}, config)
        if etat.get("reponse") != "Quel est votre numéro de contrat ?":
            break
        print("Agent :", etat["reponse"])
    if "__interrupt__" in etat:
        demande = etat["__interrupt__"][0].value
        journal, dossier = ouvrir_journal(), config["configurable"]["thread_id"][:8]
        print(f"\n=== Dossier {dossier} à valider ===\n{formater(demande)}\n")
        avis_presente(journal, dossier, demande["pieces_manquantes"])
        accepte = input("Gestionnaire, accepter ? (o/n) : ").strip().lower() == "o"
        avis_valide(journal, dossier, accepte)
        etat = graphe.invoke(Command(resume={"accepte": accepte}), config)
    print("\nRéponse :", etat["reponse"])


if __name__ == "__main__":
    main()
