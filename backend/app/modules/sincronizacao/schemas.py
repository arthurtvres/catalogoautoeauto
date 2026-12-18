from datetime import datetime

from pydantic import BaseModel


class Estado(BaseModel):
    # nenhum = nunca pediram | pendente = esperando a máquina | rodando | ok | erro
    status: str
    pedido_por: str | None = None
    mensagem: str | None = None
    total: int | None = None
    terminada_em: datetime | None = None
    espera_segundos: int = 0  # >0: acabou de atualizar, o botão fica travado esse tempo
