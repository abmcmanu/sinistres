# Copilote sinistres habitation : préparer un dégât des eaux

Prototype d'apprentissage. Il prépare le dossier, un gestionnaire décide.
Toutes les données sont fictives.

## Le problème

- En assurance habitation, le délai moyen d'indemnisation est de 49 jours après l'ouverture du sinistre ; un dossier sur dix dépasse 230 jours ([ACPR, 2026](https://acpr.banque-france.fr/fr/actualites/enseignements-de-lenquete-portant-sur-lindemnisation-de-dommages-en-automobile-et-multirisques)). Ces chiffres couvrent tous les sinistres habitation.
- Le dégât des eaux est le sinistre le plus fréquent : 39 % des sinistres indemnisés en 2025, 1 263 € en moyenne ([bilan France Assureurs, repris ici](https://www.jechange.fr/assurance/habitation/news/degat-des-eaux-toutes-les-19-secondes-1-6-million-sinistres-2025)).

Avant de décider, il faut retrouver le contrat, lire garanties et exclusions, et réclamer les pièces manquantes. Le prototype vise cette préparation, pas l'expertise ni les réparations.

## Exemple

L'assuré écrit : « Contrat C001, un tuyau a lâché sous mon évier. »

Le gestionnaire reçoit un avis (« couvert, à confirmer »), l'article cité et les pièces manquantes. Il valide ou reprend le dossier. L'assuré reçoit un texte fixe : rien de ce que le modèle rédige ne lui est envoyé par ce parcours.

## Comment ça marche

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

| Besoin | Réponse |
|---|---|
| Ordre des étapes et validation humaine | LangGraph |
| Retrouver les articles | LlamaIndex, Chroma, bge-m3 |
| Ne pas oublier une exclusion | liens entre articles (data/liens.json) |
| Protéger les contrats des autres clients | identité fixée par le programme |
| Ouvrir les outils à d'autres applications | serveur MCP |
| Modèle local | Ollama, qwen2.5:7b |

## Résultats mesurés

Petits jeux de test, sur un Mac M4. Ils guident les corrections et ne prouvent pas la fiabilité.

| Mesure | Résultat |
|---|---|
| Recherche du bon article | 4 cas sur 4 |
| Parcours complet | 5 sur 5 (2 sur 5 avant corrections, dont une attente trop stricte) |
| Tests automatisés, sans modèle | 22 réussis |
| Appel des outils, premier test | 4 sur 5 ; 4,7 s par cas (qwen2.5:7b) contre 54,7 s (qwen3:4b) |

Aucun gain de temps métier n'a été mesuré.

## Limites

- 2 contrats et 5 articles inventés.
- Le modèle peut écrire une promesse dans la note au gestionnaire : il doit vérifier les articles.
- L'agent simple (`python -m sinistres`) affiche directement le texte du modèle : usage interne seulement.
- Pas encore d'API, d'authentification, de Neo4j, de LangSmith, de Docker ni de détection de fraude.

## Lancer

Python 3.12, Ollama lancé.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r src/requirements.txt
ollama pull qwen2.5:7b
ollama pull bge-m3
pytest -q
PYTHONPATH=src python -m sinistres.parcours
```

Évaluations : `python evals/evaluer.py`, `python evals/evaluer_rag.py`, `python evals/evaluer_parcours.py`.
Démonstration MCP : `PYTHONPATH=src python -m sinistres.client_mcp`.

La CI (GitHub Actions) lance les tests à chaque push et pull request.

## Documentation

- [Contexte métier](docs/01-contexte.md)
- [Audit](docs/02-audit.md)
- [Architecture cible](docs/03-architecture.md)
- [Sécurité](docs/04-securite.md)
- [Tests et observabilité](docs/05-tests-observabilite.md)
- [Feuille de route](docs/06-roadmap.md)
- [Schéma de la cible](docs/schema.png), qui inclut des éléments pas encore construits

## Votre retour

Gestionnaires sinistres : où perdez-vous le plus de temps ? Ouvrez une « issue » sur ce dépôt pour le raconter, sans donnée client.
