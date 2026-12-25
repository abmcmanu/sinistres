"""Démonstration : PYTHONPATH=src python -m sinistres.client_mcp"""
import asyncio
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters, stdio_client

SRC = Path(__file__).parents[1]


async def main():
    serveur = StdioServerParameters(
        command=sys.executable,
        args=["-m", "sinistres.serveur_mcp"],
        env={**os.environ, "PYTHONPATH": str(SRC), "CLIENT_ID": "U1"},
    )
    async with Client(stdio_client(serveur)) as client:
        for outil in (await client.list_tools()).tools:
            print("Outil :", outil.name)
        for numero in ("C001", "C002"):
            resultat = await client.call_tool("get_contrat", {"numero": numero})
            print(numero, "->", resultat.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
