"""Formato do que a API devolve."""
from pydantic import BaseModel


class Loja(BaseModel):
    preco: float | None
    estoque: float
    reservado: float
    disponivel: float


class UltimaCompra(BaseModel):
    """Só vai para comprador e admin. O vendedor nunca recebe isto."""
    data: str | None  # AAAA-MM-DD
    valor: float | None  # preço unitário na nota de entrada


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
    foto_personalizada: bool = False  # True = foto enviada pelo comprador (não é a do R2)
    imperatriz: Loja
    maraba: Loja | None = None  # None quando a empresa não tem Marabá (AutoLeve)
    ultima_compra: UltimaCompra | None = None  # None para vendedor ou produto nunca comprado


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
    com_estoque: int | None = None
    sem_estoque: int | None = None


class EdicaoProduto(BaseModel):
    """Só o que vier é alterado. Texto vazio apaga (menos o nome, que é obrigatório)."""
    nome: str | None = None
    aplicacao: str | None = None
    marca: str | None = None
    ref_montadora: str | None = None
