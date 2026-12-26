"""Indicateurs et relances. Le journal ne contient pas le texte des messages.

PYTHONPATH=src python -m sinistres.suivi                    indicateurs et relances
PYTHONPATH=src python -m sinistres.suivi recue ID photo     une pièce est arrivée
"""
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median

FICHIER = Path(__file__).parents[2] / "data" / "suivi.db"
DELAI_RELANCE = timedelta(days=3)
RELANCES_MAX = 2
SEUIL_ATTENTE = timedelta(days=1)


def maintenant() -> datetime:
    return datetime.now(timezone.utc)


def ouvrir_journal(chemin=FICHIER) -> sqlite3.Connection:
    base = sqlite3.connect(chemin)
    base.row_factory = sqlite3.Row
    base.execute(
        "CREATE TABLE IF NOT EXISTS dossiers (id TEXT PRIMARY KEY, avis_le TEXT,"
        " valide_le TEXT, accepte INTEGER, pieces TEXT,"
        " relances INTEGER DEFAULT 0, derniere_relance TEXT)"
    )
    return base


def avis_presente(base, dossier: str, pieces: list[str], quand=None):
    with base:
        base.execute(
            "INSERT INTO dossiers (id, avis_le, pieces) VALUES (?, ?, ?)",
            (dossier, (quand or maintenant()).isoformat(), ",".join(pieces)),
        )


def avis_valide(base, dossier: str, accepte: bool, quand=None):
    with base:
        base.execute(
            "UPDATE dossiers SET valide_le = ?, accepte = ? WHERE id = ?",
            ((quand or maintenant()).isoformat(), int(accepte), dossier),
        )


def piece_recue(base, dossier: str, piece: str):
    ligne = base.execute("SELECT pieces FROM dossiers WHERE id = ?", (dossier,)).fetchone()
    if ligne is None:
        raise ValueError(f"Dossier inconnu : {dossier}")
    restantes = [p for p in ligne["pieces"].split(",") if p and p != piece]
    with base:
        base.execute("UPDATE dossiers SET pieces = ? WHERE id = ?", (",".join(restantes), dossier))


def indicateurs(base) -> dict:
    lignes = base.execute("SELECT * FROM dossiers WHERE valide_le IS NOT NULL").fetchall()
    durees = [
        (datetime.fromisoformat(l["valide_le"]) - datetime.fromisoformat(l["avis_le"])).total_seconds()
        for l in lignes
    ]
    return {
        "dossiers_valides": len(lignes),
        "validation_mediane_s": round(median(durees), 1) if durees else None,
        "part_avis_repris": round(sum(not l["accepte"] for l in lignes) / len(lignes), 2) if lignes else None,
    }


def en_attente(base, quand=None) -> list[str]:
    """Dossiers que le gestionnaire n'a pas traités dans le délai."""
    limite = (quand or maintenant()) - SEUIL_ATTENTE
    lignes = base.execute("SELECT id, avis_le FROM dossiers WHERE valide_le IS NULL")
    return [l["id"] for l in lignes if datetime.fromisoformat(l["avis_le"]) <= limite]


def preparer_relances(base, quand=None) -> list[dict]:
    """Prépare les messages à texte fixe. Rien n'est envoyé."""
    quand = quand or maintenant()
    relances = []
    lignes = base.execute(
        "SELECT * FROM dossiers WHERE pieces != '' AND relances < ?", (RELANCES_MAX,)
    ).fetchall()
    for l in lignes:
        dernier = datetime.fromisoformat(l["derniere_relance"] or l["avis_le"])
        if quand - dernier < DELAI_RELANCE:
            continue
        pieces = l["pieces"].replace("facture_plombier", "facture du plombier").replace(",", ", ")
        relances.append({
            "dossier": l["id"],
            "message": f"Pour avancer votre dossier, merci d'envoyer : {pieces}.",
        })
        with base:
            base.execute(
                "UPDATE dossiers SET relances = relances + 1, derniere_relance = ? WHERE id = ?",
                (quand.isoformat(), l["id"]),
            )
    return relances


def main():
    base = ouvrir_journal()
    if len(sys.argv) == 4 and sys.argv[1] == "recue":
        piece_recue(base, sys.argv[2], sys.argv[3])
        print("Pièce enregistrée.")
        return
    print("Indicateurs :", indicateurs(base))
    print("En attente de validation :", en_attente(base))
    print("Relances à envoyer :", preparer_relances(base))


if __name__ == "__main__":
    main()
