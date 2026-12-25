# Tests et observabilité

- Unitaires (pytest) : outils, schémas, routage du graphe, sans LLM.
- Évaluation : 20 cas fictifs avec la clause attendue.
- Cas hostiles : injection de prompt, pièce illisible, contrat inexistant.
- LangSmith : traces, jeux d'évaluation, latence, tokens (données fictives uniquement).
- CI : lint et tests unitaires à chaque push ; évaluations avant une version.
