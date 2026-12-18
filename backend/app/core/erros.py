"""Erro "de negócio": a mensagem (em português) vai direto para a tela."""


class Recusado(Exception):
    def __init__(self, mensagem: str, status: int = 422):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status
