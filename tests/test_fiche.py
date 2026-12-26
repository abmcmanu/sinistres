from sinistres.fiche import formater


def demande(**changements):
    base = {
        "message": "C001, fuite sous l'évier",
        "clauses": [
            {"article": "Article 1", "texte": "Fuites couvertes."},
            {"article": "Article 2", "texte": "Défaut d'entretien exclu."},
            {"article": "Article 3", "texte": "Photo et facture."},
        ],
        "proposition": {"avis": "couvert_a_confirmer", "articles": ["Article 1"],
                        "explication": "Fuite accidentelle."},
        "pieces_manquantes": ["facture_plombier"],
    }
    return base | changements


def test_exclusion_affichee_meme_non_citee():
    fiche = formater(demande())
    assert "Exclusions à vérifier" in fiche and "Défaut d'entretien exclu." in fiche
    assert "Couvert, à confirmer" in fiche
    assert "facture du plombier" in fiche and "facture_plombier" not in fiche


def test_ordre_des_sections():
    fiche = formater(demande())
    titres = ["Articles cités", "Exclusions à vérifier", "Autres articles consultés",
              "Note du modèle"]
    positions = [fiche.index(t) for t in titres]
    assert positions == sorted(positions)


def test_aucune_piece_manquante():
    assert "Pièces manquantes : aucune" in formater(demande(pieces_manquantes=[]))
