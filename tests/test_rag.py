from llama_index.core.embeddings import MockEmbedding

from sinistres.outils import creer_outils
from sinistres.rag import chercher, creer_index, lire_articles

# Faux embedding : teste le filtrage et les droits, pas la pertinence
INDEX = creer_index(MockEmbedding(embed_dim=8))


def test_decoupage_par_article():
    articles = lire_articles()
    assert len(articles) == 5
    assert articles[0].metadata == {"article": "Article 1", "garantie": "degat_des_eaux"}


def test_seules_les_garanties_du_contrat_sont_consultees():
    resultats = chercher(INDEX, "fuite", ["vol"], k=5)
    assert [r["article"] for r in resultats] == ["Article 4"]


def test_contrat_d_un_autre_client_sans_clause():
    chercher_clause = creer_outils("U1", INDEX)[2]
    assert chercher_clause("C002", "incendie") == {"erreur": "Contrat introuvable"}
