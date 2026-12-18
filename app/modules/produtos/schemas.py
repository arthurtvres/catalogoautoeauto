"""Formato do que a API devolve."""
from pydantic import BaseModel


class Loja(BaseModel):
    preco: float | None
    estoque: float
    reservado: float
    disponivel: float


class Produto(BaseModel):
    id: int
    cod_interno: str
    cod_produto: str
    nome: str
    aplicacao: str | None
    ref_montadora: str | None
    codigo_barras: str | None
    marca_id: int | None
    marca: str | None
    categoria_id: int | None
    categoria: str | None
    grupo_id: int | None
    grupo: str | None
    unidade: str | None
    qtd_embalagem: float | None
    foto_url: str | None
    imperatriz: Loja
    maraba: Loja


class ListaProdutos(BaseModel):
    total: int
    pagina: int
    por_pagina: int
    aproximada: bool = False  # True = não achou igual; são resultados parecidos
    itens: list[Produto]


class Categoria(BaseModel):
    id: int
    nome: str
    qtd_produtos: int


class Marca(BaseModel):
    id: int
    nome: str
    qtd_produtos: int


class Veiculo(BaseModel):
    nome: str
    qtd_produtos: int


class Atualizacao(BaseModel):
    atualizado_em: str | None
    total: int | None
