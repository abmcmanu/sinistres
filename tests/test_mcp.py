import asyncio

from llama_index.core.embeddings import MockEmbedding
from mcp import Client

from sinistres.rag import creer_index
from sinistres.serveur_mcp import creer_serveur

INDEX = creer_index(MockEmbedding(embed_dim=8))


def appeler(action):
    async def executer():
        async with Client(creer_serveur("U1", INDEX)) as client:
            return await action(client)

    return asyncio.run(executer())


def test_outils_publies():
    outils = appeler(lambda c: c.list_tools()).tools
    assert {o.name for o in outils} == {"get_contrat", "pieces_manquantes", "chercher_clause"}
    # Le client ne peut pas choisir son identité
    assert all("client_id" not in o.input_schema["properties"] for o in outils)


def test_contrat_du_client():
    res = appeler(lambda c: c.call_tool("get_contrat", {"numero": "C001"}))
    assert "Confort" in res.content[0].text


def test_contrat_d_un_autre_client_refuse():
    res = appeler(lambda c: c.call_tool("get_contrat", {"numero": "C002"}))
    assert "introuvable" in res.content[0].text
    assert "Essentiel" not in res.content[0].text
