import re
from pathlib import Path

import chromadb
from llama_index.core import StorageContext, VectorStoreIndex
from llama_index.core.schema import TextNode
from llama_index.core.vector_stores import FilterOperator, MetadataFilter, MetadataFilters
from llama_index.vector_stores.chroma import ChromaVectorStore

FICHIER = Path(__file__).parents[2] / "data" / "conditions_generales.md"
TITRE = re.compile(r"^## (Article \d+) \| (\w+) \| (.+)$", re.MULTILINE)


def lire_articles() -> list[TextNode]:
    """Un article = un morceau, avec sa garantie en métadonnée."""
    morceaux = TITRE.split(FICHIER.read_text(encoding="utf-8"))[1:]
    return [
        TextNode(
            id_=article,  # identifiant fixe : pas de doublon si on réindexe
            text=f"{titre}. {corps.strip()}",
            metadata={"article": article, "garantie": garantie},
        )
        for article, garantie, titre, corps in zip(*[iter(morceaux)] * 4)
    ]


def creer_index(modele_embedding) -> VectorStoreIndex:
    """Index en mémoire, reconstruit à chaque lancement."""
    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection(
        f"cg_{type(modele_embedding).__name__}", metadata={"hnsw:space": "cosine"}
    )
    stockage = StorageContext.from_defaults(
        vector_store=ChromaVectorStore(chroma_collection=collection)
    )
    return VectorStoreIndex(
        lire_articles(), storage_context=stockage, embed_model=modele_embedding
    )


def chercher(index, question: str, garanties: list[str], k: int = 2) -> list[dict]:
    """Cherche uniquement dans les articles des garanties du contrat."""
    filtre = MetadataFilters(filters=[
        MetadataFilter(key="garantie", value=garanties, operator=FilterOperator.IN)
    ])
    resultats = index.as_retriever(similarity_top_k=k, filters=filtre).retrieve(question)
    return [
        {"article": r.node.metadata["article"], "texte": r.node.get_content()}
        for r in resultats
    ]
