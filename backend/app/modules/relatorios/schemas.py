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
    valor: float
    lucro: float
    quantidade_anterior: float | None = None  # None = não vendeu no mês anterior
    posicao_anterior: int | None = None
    variacao_pct: float | None = None  # None = sem base de comparação


class Totais(BaseModel):
    faturamento: float
    lucro: float


class Ranking(BaseModel):
    mes: date
    mes_anterior: date
    total: int
    itens: list[ItemRanking]
    totais: Totais | None = None  # só acesso geral e admin


class Meses(BaseModel):
    meses: list[date]
