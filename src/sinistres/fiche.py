"""Fiche lisible présentée au gestionnaire avant sa décision."""
import json
import textwrap

from sinistres.liens import FICHIER as FICHIER_LIENS

AVIS = {
    "couvert_a_confirmer": "Couvert, à confirmer",
    "exclusion_possible": "Exclusion possible",
    "incertain": "Incertain : à examiner",
}
PIECES = {"photo": "photo", "facture_plombier": "facture du plombier"}


def articles_exclusion() -> set[str]:
    liens = json.loads(FICHIER_LIENS.read_text(encoding="utf-8"))
    return {lien["vers"] for lien in liens if lien["relation"] == "EXCLU_PAR"}


def _bloc(texte: str) -> str:
    return textwrap.fill(texte, width=76, initial_indent="   ", subsequent_indent="   ")


def formater(demande: dict) -> str:
    """Les textes d'articles viennent du contrat, pas du modèle."""
    proposition = demande["proposition"]
    exclusions = articles_exclusion()
    cites = set(proposition["articles"])
    lignes = [
        "Message de l'assuré", _bloc(demande["message"]), "",
        f"Avis proposé : {AVIS[proposition['avis']]}",
    ]
    for titre, garder in (
        ("Articles cités", lambda c: c["article"] in cites and c["article"] not in exclusions),
        ("Exclusions à vérifier", lambda c: c["article"] in exclusions),
        ("Autres articles consultés", lambda c: c["article"] not in cites | exclusions),
    ):
        choisis = [c for c in demande["clauses"] if garder(c)]
        if choisis:
            lignes += ["", titre]
            for clause in choisis:
                marque = " (cité)" if clause["article"] in cites & exclusions else ""
                lignes.append(_bloc(f"{clause['article']}{marque}. {clause['texte']}"))
    manque = ", ".join(PIECES.get(p, p) for p in demande["pieces_manquantes"]) or "aucune"
    lignes += [
        "", f"Pièces manquantes : {manque}",
        "", "Note du modèle (peut se tromper)", _bloc(proposition["explication"]),
    ]
    return "\n".join(lignes)
