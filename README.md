# Copilote sinistres habitation : dégât des eaux

Un prototype qui prépare le dossier d'un sinistre pour le gestionnaire, qui reste seul décideur.
Projet d'apprentissage, sur des données fictives.

## Le problème

- En assurance habitation, l'indemnisation prend en moyenne 49 jours après l'ouverture du sinistre, et un dossier sur dix dépasse 230 jours ([ACPR, 2026](https://acpr.banque-france.fr/fr/actualites/enseignements-de-lenquete-portant-sur-lindemnisation-de-dommages-en-automobile-et-multirisques), tous sinistres habitation).
- Le dégât des eaux est le sinistre le plus fréquent : 39 % des sinistres indemnisés en 2025, pour 1 263 € en moyenne ([bilan France Assureurs, repris ici](https://www.jechange.fr/assurance/habitation/news/degat-des-eaux-toutes-les-19-secondes-1-6-million-sinistres-2025)).

Avant toute décision, il faut retrouver le contrat, lire les garanties et les exclusions, puis réclamer les pièces manquantes. Le prototype vise cette préparation, pas l'expertise ni les réparations.

## La solution

L'assuré écrit par exemple : « Contrat C001, un tuyau a lâché sous mon évier. »

1. Le programme vérifie que le contrat appartient à l'assuré.
2. Il liste les pièces manquantes.
3. Il retrouve les articles applicables et les exclusions liées.
4. Il propose un avis argumenté.
5. Le gestionnaire lit une fiche (articles, exclusions, pièces), puis valide ou reprend le dossier.

L'assuré reçoit un message à texte fixe : ce que le modèle rédige reste chez le gestionnaire.

```mermaid
flowchart LR
    A[Message de l'assuré] --> B[Qualification]
    B --> C[Pièces manquantes]
    C --> D[Garanties et exclusions]
    D --> E[Proposition]
    E --> F{Gestionnaire}
    F --> G[Réponse à l'assuré]
    D -- numéro absent ou contrat refusé --> G
```

## Choix techniques

| Besoin | Réponse |
|---|---|
| Ordre des étapes et validation humaine | LangGraph |
| Recherche des articles | LlamaIndex, Chroma, bge-m3 |
| Ne pas oublier une exclusion | liens entre articles (`data/liens.json`) |
| Protéger les contrats des autres clients | identité fixée par le programme |
| Ouvrir les outils à d'autres applications | serveur MCP |
| Exécution locale | Ollama, qwen2.5:7b |

## Suivi et relances

Objectif : qu'aucun dossier ne reste en attente sans que quelqu'un le sache.

- Temps de validation de chaque dossier et part des avis repris par le gestionnaire.
- Relance préparée après 3 jours sans pièce, 2 fois au maximum. L'envoi reste à brancher sur le processus métier.
- Signalement d'un dossier non validé après 1 jour.

## Résultats

Petits jeux de test sur un Mac M4 : des repères pour progresser, pas une preuve de fiabilité.

| Mesure | Résultat |
|---|---|
| Recherche du bon article | 4 cas sur 4 |
| Parcours complet | 5 sur 5 (2 sur 5 avant corrections, dont une attente de test trop stricte) |
| Tests automatisés, sans modèle | 30 réussis |
| Appel des outils, premier test | 4 sur 5 ; 4,7 s par cas (qwen2.5:7b) contre 54,7 s (qwen3:4b) |

Le gain de temps pour le gestionnaire reste à mesurer, en comparant avec une préparation à la main.

## Périmètre

- 2 contrats et 5 articles inventés.
- Le gestionnaire vérifie les articles : la note rédigée par le modèle peut se tromper.
- L'agent simple (`python -m sinistres`) affiche le texte du modèle sans validation : usage interne.

Prochaines étapes : API web, authentification, Docker, suivi avec LangSmith, puis Neo4j et détection d'anomalies.

## Lancer

Avec Python 3.12 et Ollama démarré :

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r src/requirements.txt
ollama pull qwen2.5:7b
ollama pull bge-m3
pytest -q
PYTHONPATH=src python -m sinistres.parcours
```

| Pour | Commande |
|---|---|
| Indicateurs et relances | `PYTHONPATH=src python -m sinistres.suivi` |
| Évaluer les outils | `python evals/evaluer.py` |
| Évaluer la recherche | `python evals/evaluer_rag.py` |
| Évaluer le parcours | `python evals/evaluer_parcours.py` |
| Démonstration MCP | `PYTHONPATH=src python -m sinistres.client_mcp` |

## Documentation

- [Contexte métier](docs/01-contexte.md)
- [Audit](docs/02-audit.md)
- [Architecture cible](docs/03-architecture.md)
- [Sécurité](docs/04-securite.md)
- [Tests et observabilité](docs/05-tests-observabilite.md)
- [Feuille de route](docs/06-roadmap.md)
- [Schéma de la cible](docs/schema.png), avec des éléments encore à construire
