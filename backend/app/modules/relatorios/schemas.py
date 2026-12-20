from datetime import date

from pydantic import BaseModel


class ItemRanking(BaseModel):
    posicao: int
    produto_id: int
    cod_produto: str | None = None
    cod_interno: str | None = None
    nome: str | None = None
    marca: str | None = None
    categoria: str | None = None
    quantidade: float
    valor: float | None = None  # None = sem permissão ver_faturamento
    lucro: float | None = None  # None = sem permissão ver_lucro
    quantidade_anterior: float | None = None  # None = não vendeu no mês anterior
    posicao_anterior: int | None = None
    variacao_pct: float | None = None  # None = sem base de comparação


class Totais(BaseModel):
    faturamento: float | None = None
    lucro: float | None = None


class Ranking(BaseModel):
    mes: date
    mes_anterior: date
    total: int
    itens: list[ItemRanking]
    totais: Totais | None = None  # só com a permissão ver_totais


class ItemVendedor(BaseModel):
    posicao: int
    vendedor_id: int
    nome: str
    pedidos: int
    quantidade: float
    clientes: int
    valor: float | None = None
    lucro: float | None = None
    ticket_medio: float | None = None
    valor_anterior: float | None = None
    posicao_anterior: int | None = None
    variacao_pct: float | None = None


class RankingVendedores(BaseModel):
    mes: date
    mes_anterior: date
    total: int
    itens: list[ItemVendedor]
    totais: Totais | None = None  # só com a permissão ver_totais


class Meses(BaseModel):
    meses: list[date]
