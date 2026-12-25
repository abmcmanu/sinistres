# Sécurité, fiabilité, traçabilité

| Risque | Mesure |
|---|---|
| Données personnelles | Données fictives ; masquage avant tout envoi externe |
| Traces LangSmith | Envoi à un service externe : désactivé par défaut |
| Injection de prompt dans un document | Contenu traité comme donnée ; outils en lecture seule par défaut |
| Garantie inventée | Citation obligatoire, sinon « je ne sais pas » |
| Décision automatique | Validation humaine avant toute action |
| Fuite de secrets | `.env` ignoré par Git, scan en CI |
| Traçabilité | Journal : entrée, modèle, version du prompt, sources, validateur |

À vérifier avant tout usage réel : obligations RGPD et AI Act, avec la conformité.
