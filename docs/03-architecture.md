# Architecture cible

| Agent | Entrée | Sortie (Pydantic) |
|---|---|---|
| Superviseur | état du dossier | prochain agent |
| Accueil | message assuré | déclaration, pièces manquantes |
| Documents | factures, photos | données extraites |
| Garanties | déclaration, contrat | clauses applicables et sources |
| Fraude (plus tard) | historique | score d'anomalie, indicatif |
| Décision | résultats précédents | proposition à valider |

## Composants
- Orchestration : LangGraph, avec interruption pour la validation humaine.
- RAG : LlamaIndex et Chroma sur les conditions générales.
- GraphRAG : Neo4j, liens entre contrat, garantie et exclusion.
- MCP : outils `get_contrat`, `get_sinistres`, `creer_dossier`.
- Skills : procédures métier écrites (ex. qualification d'un dégât des eaux).
- API : FastAPI.

## Arborescence prévue
src/{agents,graph,rag,mcp_server,skills,schemas,ml,security,api}, data/, tests/, .github/workflows/
