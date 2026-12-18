"""Formato do que a API de usuários recebe e devolve."""
from datetime import datetime

from pydantic import BaseModel


class Eu(BaseModel):
    id: str
    nome: str
    email: str
    papel: str
    empresas: list[str] = ["autoeauto"]  # empresas que pode ver (admin: todas)


class Usuario(BaseModel):
    id: str
    nome: str
    email: str
    papel: str
    ativo: bool
    criado_em: datetime | None = None
    empresas: list[str] = ["autoeauto"]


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
