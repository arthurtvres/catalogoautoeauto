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
    margem_pct: float | None = None  # lucro ÷ vendido × 100; None = sem permissão de ver faturamento e lucro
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


class ItemParado(BaseModel):
    produto_id: int
    cod_produto: str | None = None
    cod_interno: str | None = None
    nome: str | None = None
    marca: str | None = None
    categoria: str | None = None
    estoque_imperatriz: float
    estoque_maraba: float
    estoque_total: float
    ultima_venda: date | None = None  # None = não vendeu em nenhum dos meses carregados
    ultima_compra: date | None = None  # None = sem permissão ver_custo (ou sem compra registrada)
    custo_unitario: float | None = None  # None = sem permissão ver_custo ou custo desconhecido
    valor_parado: float | None = None


class TotaisParado(BaseModel):
    produtos: int
    unidades: float
    valor_parado: float | None = None  # só com ver_custo
    sem_custo: int | None = None  # produtos sem custo conhecido (não entram no valor); só com ver_custo


class EstoqueParado(BaseModel):
    janela: int
    desde: date  # só conta venda a partir deste mês
    tem_maraba: bool
    total: int
    itens: list[ItemParado]
    totais: TotaisParado


class ItemRuptura(BaseModel):
    produto_id: int
    cod_produto: str | None = None
    cod_interno: str | None = None
    nome: str | None = None
    marca: str | None = None
    categoria: str | None = None
    giro_mensal: float  # média de unidades vendidas por mês (últimos 3 meses fechados)
    venda_mensal: float | None = None  # média de R$ por mês; só com ver_faturamento
    disp_imperatriz: float
    disp_maraba: float
    disp_total: float
    cobertura_dias: float | None = None
    situacao: str  # "zerado" | "baixo"
    ultima_compra: date | None = None  # só com ver_custo


class TotaisRuptura(BaseModel):
    zerados: int
    baixos: int
    venda_mensal_em_risco: float | None = None  # venda média/mês dos zerados; só com ver_faturamento


class Ruptura(BaseModel):
    dias: int
    meses_base: list[date]
    tem_maraba: bool
    total: int
    itens: list[ItemRuptura]
    totais: TotaisRuptura


class ItemCliente(BaseModel):
    cliente_id: int
    nome: str
    email: str | None = None
    telefone: str | None = None
    ultima_compra: date
    dias_sem_comprar: int
    pedidos: int
    valor: float | None = None  # None = sem permissão ver_faturamento
    ticket_medio: float | None = None


class TotaisClientes(BaseModel):
    clientes: int
    valor: float | None = None


class ClientesParados(BaseModel):
    dias: int
    pedidos_min: int
    dados_desde: date | None = None
    total: int
    itens: list[ItemCliente]
    totais: TotaisClientes
