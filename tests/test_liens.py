from sinistres.liens import completer


def test_ajoute_exclusions_et_pieces():
    res = completer([{"article": "Article 1", "texte": "Fuites"}])
    assert [c["article"] for c in res] == ["Article 1", "Article 2", "Article 3"]


def test_pas_de_doublon():
    res = completer([{"article": "Article 2", "texte": ""}, {"article": "Article 1", "texte": ""}])
    assert [c["article"] for c in res] == ["Article 2", "Article 1", "Article 3"]


def test_article_sans_lien():
    clauses = [{"article": "Article 4", "texte": "Vol"}]
    assert completer(clauses) == clauses
