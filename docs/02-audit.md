# Audit de l'existant

## Dépôt (constaté le 25/12/2026)
Le dossier était vide : pas de code, de données, de tests ni de CI.

## Poste
| Élément | État |
|---|---|
| Mac M4 | déclaré |
| Ollama, qwen3:4b | utilisé ; environ 32 tokens/s mesurés |
| Réflexion du modèle | probablement active lors du test (472 tokens), à désactiver |
| Version de Python, RAM, Docker, Git | à vérifier |

Vérification : `python3 --version; git --version; docker --version; ollama list`

## Processus métier actuel (hypothèse, à confirmer)
1. Déclaration par téléphone ou formulaire.
2. Demande de pièces, souvent en plusieurs allers-retours.
3. Lecture manuelle des conditions générales.
4. Expertise si nécessaire.
5. Décision puis indemnisation.

## Questions ouvertes
- Quels délais et quels volumes aujourd'hui ?
- Quelles conditions générales utiliser (fictives à rédiger) ?
- Quels systèmes simuler (contrats, sinistres) ?
