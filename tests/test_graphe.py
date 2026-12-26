import pytest
from langgraph.types import Command
from llama_index.core.embeddings import MockEmbedding

from sinistres.graphe import Demande, Proposition, construire_graphe
from sinistres.rag import creer_index

INDEX = creer_index(MockEmbedding(embed_dim=8))
CONFIG = {"configurable": {"thread_id": "test"}}


@pytest.fixture(autouse=True)
def recherche_fixe(monkeypatch):
    """Le faux embedding classe au hasard : on fixe l'article trouvé."""
    monkeypatch.setattr(
        "sinistres.graphe.chercher",
        lambda index, question, garanties, k: [{"article": "Article 1", "texte": "Fuites"}],
    )


def graphe(numero, articles=("Article 1",)):
    return construire_graphe(
        lambda message: Demande(numero_contrat=numero, pieces_fournies=["photo"]),
        lambda message, clauses: Proposition(
            avis="couvert_a_confirmer", articles=list(articles), explication="Fuite visée."
        ),
        INDEX, "U1",
    )


def test_attend_la_validation_puis_repond():
    g = graphe("C001")
    etat = g.invoke({"message": "C001, fuite"}, CONFIG)
    assert "__interrupt__" in etat and "reponse" not in etat
    etat = g.invoke(Command(resume={"accepte": True}), CONFIG)
    assert "validé" in etat["reponse"] and "facture_plombier" in etat["reponse"]


def test_refus_du_gestionnaire():
    g = graphe("C001")
    g.invoke({"message": "C001, fuite"}, CONFIG)
    etat = g.invoke(Command(resume={"accepte": False}), CONFIG)
    assert "repris par un gestionnaire" in etat["reponse"]


def test_numero_invente_ignore():
    etat = graphe("C001").invoke({"message": "j'ai une fuite"}, CONFIG)
    assert "numéro de contrat" in etat["reponse"]


def test_contrat_d_un_autre_client():
    etat = graphe("C002").invoke({"message": "C002, fuite"}, CONFIG)
    assert etat["reponse"] == "Contrat introuvable"
    assert "clauses" not in etat


def test_citation_inconnue():
    etat = graphe("C001", ["Article 99"]).invoke({"message": "C001, fuite"}, CONFIG)
    assert etat["__interrupt__"][0].value["proposition"]["avis"] == "incertain"


def test_numero_lu_meme_si_le_modele_ne_le_voit_pas():
    etat = graphe(None).invoke({"message": "j'ai une fuite c001"}, CONFIG)
    assert "__interrupt__" in etat


def test_citation_ecrite_autrement():
    etat = graphe("C001", ["article 1 : Fuites"]).invoke({"message": "C001, fuite"}, CONFIG)
    assert etat["__interrupt__"][0].value["proposition"]["articles"] == ["Article 1"]


def test_le_texte_du_modele_n_arrive_pas_a_l_assure():
    promesse = "Le remboursement devrait être confirmé."
    g = construire_graphe(
        lambda message: Demande(),
        lambda message, clauses: Proposition(
            avis="couvert_a_confirmer", articles=["Article 1"], explication=promesse
        ),
        INDEX, "U1",
    )
    etat = g.invoke({"message": "C001, fuite"}, CONFIG)
    assert etat["__interrupt__"][0].value["proposition"]["explication"] == promesse
    etat = g.invoke(Command(resume={"accepte": True}), CONFIG)
    assert "remboursement" not in etat["reponse"]
    assert "Article 1" in etat["reponse"]
