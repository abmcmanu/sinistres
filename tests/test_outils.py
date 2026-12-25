from sinistres.outils import creer_outils

get_contrat, pieces_manquantes = creer_outils("U1")


def test_contrat_du_client():
    contrat = get_contrat("c001 ")
    assert contrat["formule"] == "Confort"
    assert "client_id" not in contrat


def test_contrat_d_un_autre_client_refuse():
    assert get_contrat("C002") == {"erreur": "Contrat introuvable"}


def test_contrat_inexistant():
    assert get_contrat("C999") == {"erreur": "Contrat introuvable"}


def test_pieces_manquantes():
    assert pieces_manquantes(["photo"]) == ["facture_plombier"]
    assert pieces_manquantes([]) == ["photo", "facture_plombier"]
