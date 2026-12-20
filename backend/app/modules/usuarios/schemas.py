"""Formato do que a API de usuários recebe e devolve."""
from datetime import datetime

from pydantic import BaseModel


class Eu(BaseModel):
    id: str
    nome: str
    email: str
    papel: str
    empresas: list[str] = ["autoeauto"]  # empresas que pode ver (admin: todas)
    permissoes: list[str] = []  # o que ele pode usar (padrão da função ou personalizado pelo admin)


class Usuario(BaseModel):
    id: str
    nome: str
    email: str
    papel: str
    ativo: bool
    criado_em: datetime | None = None
    empresas: list[str] = ["autoeauto"]
    permissoes: list[str] = []
    personalizadas: bool = False  # True = o admin mudou em relação ao padrão da função


class UsuarioNovo(BaseModel):
    nome: str
    email: str
    senha: str
    papel: str = "vendedor"
    empresas: list[str] | None = None  # só o admin define; vazio = só Auto e Auto


class UsuarioAtualiza(BaseModel):
    nome: str | None = None
    ativo: bool | None = None
    papel: str | None = None
    empresas: list[str] | None = None


class NovaSenha(BaseModel):
    senha: str


class PermissoesNovas(BaseModel):
    permissoes: list[str] | None = None  # None = volta ao padrão da função
