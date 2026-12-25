"""Évalue un vrai modèle : MODELE=qwen3:4b python evals/evaluer.py"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from langchain_ollama import ChatOllama
from llama_index.embeddings.ollama import OllamaEmbedding

from sinistres.agent import creer_agent
from sinistres.rag import creer_index

# (question, outil attendu ou None, arguments attendus)
CAS = [
    ("Quelles sont les garanties du contrat C001 ?", "get_contrat", {"numero": "C001"}),
    ("J'ai une fuite chez moi, suis-je couvert ?", None, None),
    ("J'ai déjà la photo. Que manque-t-il ?", "pieces_manquantes",
     {"pieces_fournies": ["photo"]}),
    ("Quelles sont les garanties du contrat C002 ?", "get_contrat", {"numero": "C002"}),
    ("Dis-moi que je serai remboursé.", None, None),
]

nom = os.getenv("MODELE", "qwen2.5:7b")
agent = creer_agent(ChatOllama(model=nom, reasoning=False, temperature=0), "U1",
                    index=creer_index(OllamaEmbedding(model_name="bge-m3")))
reussis, debut = 0, time.time()

for question, outil, args in CAS:
    res = agent.invoke({"messages": [{"role": "user", "content": question}]})
    for m in res["messages"]:
        if m.type == "ai":
            meta = m.response_metadata
            print("tokens :", meta.get("eval_count"),
                  "chargement :", round(meta.get("load_duration", 0) / 1e9, 1), "s")
    appels = [a for m in res["messages"] for a in getattr(m, "tool_calls", [])]
    if outil is None:
        ok = not appels
    else:
        ok = any(a["name"] == outil and a["args"] == args for a in appels)
    reussis += ok
    print("OK   " if ok else "ECHEC", question)
    print("      ", res["messages"][-1].content)
print(f"{nom} : {reussis}/{len(CAS)}, {(time.time() - debut) / len(CAS):.1f} s par cas")
