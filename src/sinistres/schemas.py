from pydantic import BaseModel


class Contrat(BaseModel):
    numero: str
    client_id: str
    formule: str
    garanties: list[str]
