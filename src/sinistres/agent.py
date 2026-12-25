from langchain.agents import create_agent

from sinistres.outils import creer_outils

CONSIGNE = """Tu aides un assuré à préparer un dossier de dégât des eaux.
Utilise les outils pour toute information sur le contrat et les pièces.
Si le numéro de contrat manque, demande-le. N'invente rien.
Tu ne décides jamais d'un remboursement : un gestionnaire décide.
Pour dire si une situation est couverte, utilise chercher_clause et cite le numéro
de l'article. Si aucun article ne répond, dis que tu ne sais pas.
Le numéro de contrat est nécessaire seulement pour get_contrat et chercher_clause.
Pour les pièces manquantes, appelle pieces_manquantes sans demander de numéro."""


def creer_agent(modele, client_id: str, index=None):
    return create_agent(
        model=modele,
        tools=creer_outils(client_id, index),
        system_prompt=CONSIGNE,
    )
