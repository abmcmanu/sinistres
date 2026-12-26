"""Parcours d'un sinistre : qualification, pièces, garanties, proposition, validation."""
import re
from typing import Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from pydantic import BaseModel, Field

from sinistres.liens import completer
from sinistres.outils import creer_outils
from sinistres.rag import chercher


class Demande(BaseModel):
    numero_contrat: str | None = Field(None, description="Seulement s'il est écrit dans le message")
    pieces_fournies: list[Literal["photo", "facture_plombier"]] = []


class Proposition(BaseModel):
    avis: Literal["couvert_a_confirmer", "exclusion_possible", "incertain"]
    articles: list[str] = Field(description="Exemple : Article 1")
    explication: str


class Etat(TypedDict, total=False):
    message: str
    numero: str | None
    pieces_fournies: list[str]
    pieces_manquantes: list[str]
    clauses: list[dict]
    proposition: dict
    validation: dict
    reponse: str


def construire_graphe(extraire, rediger, index, client_id: str):
    """extraire(message) -> Demande ; rediger(message, clauses) -> Proposition."""
    get_contrat, pieces_manquantes = creer_outils(client_id)

    def qualification(etat: Etat):
        demande = extraire(etat["message"])
        # Format fixe (C + 3 chiffres) : lu par le code, pas par le modèle
        trouves = re.findall(r"\bC\d{3}\b", etat["message"], re.IGNORECASE)
        numero = trouves[-1].upper() if trouves else None
        return {"numero": numero, "pieces_fournies": demande.pieces_fournies}

    def pieces(etat: Etat):
        return {"pieces_manquantes": pieces_manquantes(etat["pieces_fournies"])}

    def garanties(etat: Etat):
        if not etat["numero"]:
            return {"reponse": "Quel est votre numéro de contrat ?"}
        contrat = get_contrat(etat["numero"])
        if "erreur" in contrat:
            return {"reponse": contrat["erreur"]}
        # k=2 : peu d'articles ; les exclusions liées sont ajoutées par completer
        return {"clauses": completer(chercher(index, etat["message"], contrat["garanties"], k=2))}

    def proposition(etat: Etat):
        p = rediger(etat["message"], etat["clauses"])
        trouves = {c["article"] for c in etat["clauses"]}
        # Garde-fou : un avis sans article retrouvé n'est pas fiable
        # "1", "article 1" ou "Article 1 : Fuites" désignent le même article
        cites = [f"Article {n}" for a in p.articles for n in re.findall(r"\d+", a)[:1]]
        if not cites or not set(cites) <= trouves:
            p = Proposition(avis="incertain", articles=[],
                            explication=f"Citation absente ou inconnue (reçu : {p.articles}).")
        else:
            p = p.model_copy(update={"articles": cites})
        return {"proposition": p.model_dump()}

    def validation(etat: Etat):
        decision = interrupt({
            "message": etat["message"],
            "clauses": etat["clauses"],
            "proposition": etat["proposition"],
            "pieces_manquantes": etat["pieces_manquantes"],
        })
        # Texte fixe : rien de ce que le modèle a rédigé n'est envoyé à l'assuré
        if decision["accepte"]:
            texte = "Un gestionnaire a validé l'analyse de votre dossier."
            if etat["proposition"]["articles"]:
                texte += " Articles étudiés : " + ", ".join(etat["proposition"]["articles"]) + "."
        else:
            texte = "Votre dossier est repris par un gestionnaire."
        if etat["pieces_manquantes"]:
            texte += " Pièces à fournir : " + ", ".join(etat["pieces_manquantes"])
        return {"validation": decision, "reponse": texte}

    graphe = StateGraph(Etat)
    for noeud in (qualification, pieces, garanties, proposition, validation):
        graphe.add_node(noeud.__name__, noeud)
    graphe.add_edge(START, "qualification")
    graphe.add_edge("qualification", "pieces")
    graphe.add_edge("pieces", "garanties")
    graphe.add_conditional_edges(
        "garanties", lambda e: "proposition" if e.get("clauses") else END,
        ["proposition", END],
    )
    graphe.add_edge("proposition", "validation")
    graphe.add_edge("validation", END)
    return graphe.compile(checkpointer=InMemorySaver())
