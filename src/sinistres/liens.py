"""Graphe des articles : ajoute à la recherche ce qui est lié aux articles trouvés."""
import json
from pathlib import Path

from sinistres.rag import lire_articles

FICHIER = Path(__file__).parents[2] / "data" / "liens.json"


def completer(clauses: list[dict]) -> list[dict]:
    liens = json.loads(FICHIER.read_text(encoding="utf-8"))
    articles = {n.metadata["article"]: n.get_content() for n in lire_articles()}
    presents = {c["article"] for c in clauses}
    ajouts = []
    for clause in clauses:
        for lien in liens:
            cible = lien["vers"]
            if lien["de"] == clause["article"] and cible not in presents:
                presents.add(cible)
                ajouts.append({"article": cible, "texte": articles[cible]})
    return clauses + ajouts
