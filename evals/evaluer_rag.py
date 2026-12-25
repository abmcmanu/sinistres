"""Vérifie que la bonne clause est retrouvée : python evals/evaluer_rag.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from llama_index.embeddings.ollama import OllamaEmbedding

from sinistres.rag import chercher, creer_index

CAS = [
    ("L'eau coule sous mon évier", "Article 1"),
    ("Des moisissures sont apparues à cause de l'humidité", "Article 2"),
    ("Sous combien de temps dois-je déclarer ?", "Article 3"),
    ("On a forcé ma porte et pris mon ordinateur", "Article 4"),
]

index = creer_index(OllamaEmbedding(model_name="bge-m3"))
reussis = 0
for question, attendu in CAS:
    trouves = [r["article"] for r in chercher(index, question, ["degat_des_eaux", "vol"])]
    reussis += attendu in trouves
    print("OK   " if attendu in trouves else "ECHEC", question, trouves)
print(f"{reussis}/{len(CAS)}")
