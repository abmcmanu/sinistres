from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from sinistres.agent import creer_agent


class FauxModele(GenericFakeChatModel):
    """Modèle scripté : teste le câblage de l'agent sans Ollama."""

    def bind_tools(self, tools, **kwargs):
        return self


def test_l_agent_execute_l_outil():
    appel = {"name": "get_contrat", "args": {"numero": "C001"}, "id": "1"}
    modele = FauxModele(messages=iter([
        AIMessage(content="", tool_calls=[appel]),
        AIMessage(content="Terminé"),
    ]))
    res = creer_agent(modele, "U1").invoke(
        {"messages": [{"role": "user", "content": "Contrat C001 ?"}]}
    )
    sorties = [m.content for m in res["messages"] if m.type == "tool"]
    assert "Confort" in sorties[0]
