"""Serveur MCP (stdio). Le client connecté est fixé au lancement par CLIENT_ID."""
import os

from llama_index.embeddings.ollama import OllamaEmbedding
from mcp.server.mcpserver import MCPServer

from sinistres.outils import creer_outils
from sinistres.rag import creer_index


def creer_serveur(client_id: str, index=None) -> MCPServer:
    serveur = MCPServer("sinistres")
    for outil in creer_outils(client_id, index):
        serveur.add_tool(outil)
    return serveur


def main():
    client_id = os.environ.get("CLIENT_ID")
    if not client_id:
        raise SystemExit("CLIENT_ID manquant")
    index = creer_index(OllamaEmbedding(model_name="bge-m3"))
    creer_serveur(client_id, index).run()  # ne rien écrire sur stdout : réservé à MCP


if __name__ == "__main__":
    main()
