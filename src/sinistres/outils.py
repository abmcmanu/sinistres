import json
from pathlib import Path

from sinistres.schemas import Contrat

FICHIER = Path(__file__).parents[2] / "data" / "contrats.json"
PIECES_REQUISES = ["photo", "facture_plombier"]


def charger_contrats() -> dict[str, Contrat]:
    lignes = json.loads(FICHIER.read_text(encoding="utf-8"))
    return {ligne["numero"]: Contrat(**ligne) for ligne in lignes}


def creer_outils(client_id: str) -> list:
    """Crée les outils d'un client connecté. Le modèle ne choisit pas client_id."""

    def get_contrat(numero: str) -> dict:
        """Renvoie la formule et les garanties d'un contrat, à partir de son numéro."""
        contrat = charger_contrats().get(numero.strip().upper())
        # Même message si le contrat n'existe pas ou appartient à un autre client
        if contrat is None or contrat.client_id != client_id:
            return {"erreur": "Contrat introuvable"}
        return contrat.model_dump(exclude={"client_id"})

    def pieces_manquantes(pieces_fournies: list[str]) -> list[str]:
        """Liste les pièces à fournir pour un dégât des eaux.

        Valeurs possibles de pieces_fournies : photo, facture_plombier.
        """
        return [p for p in PIECES_REQUISES if p not in pieces_fournies]

    return [get_contrat, pieces_manquantes]
