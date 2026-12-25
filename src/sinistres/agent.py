from langchain.agents import create_agent

from sinistres.outils import creer_outils

CONSIGNE = """Tu aides un assuré à préparer un dossier de dégât des eaux.
Utilise les outils pour toute information sur le contrat et les pièces.
Si le numéro de contrat manque, demande-le. N'invente rien.
Tu ne décides jamais d'un remboursement : un gestionnaire décide."""


def creer_agent(modele, client_id: str):
    return create_agent(
        model=modele,
        tools=creer_outils(client_id),
        system_prompt=CONSIGNE,
    )
