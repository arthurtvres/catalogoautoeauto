"""Ranking de vendas por produto, mês a mês, lido do AGE (só leitura).

Mesma regra da tela "Rank de Venda" do AGE (função dados.rankingvenda, ranking por produto,
data = faturamento): pedidos faturados (f_faturou = 'S') no mês, itens com n_qtdeseparada > 0,
valor = n_prcvenda x quantidade, custo = n_vlrcusto x quantidade. É um SELECT puro: não chama
funções do AGE nem cria tabela temporária. A tela do AGE usa BuscaPrecoVenda (que pode aplicar
desconto), então o VALOR pode diferir um pouco dela; a QUANTIDADE e o ranking não dependem disso.
Os orçamentos finalizados que a função do AGE soma por cima NÃO entram aqui: precisam ser
conferidos antes (podem repetir o pedido que os faturou). Compare com a tela do AGE.
"""
from app.core import empresas
from app.core.database import conectar

SQL_RANKING = """
SELECT ipv.i_cdproduto                                              AS produto_id,
       date_trunc('month', pv.d_faturamento)::date                  AS mes,
       SUM(ipv.n_qtdeseparada)                                      AS quantidade,
       SUM(ipv.n_prcvenda * ipv.n_qtdeseparada)                     AS valor,
       SUM(ipv.n_vlrcusto * ipv.n_qtdeseparada)                     AS custo,
       COUNT(DISTINCT pv.i_cdcliente)                               AS clientes,
       COUNT(DISTINCT pv.i_nrpedido)                                AS pedidos
FROM itempedvenda ipv
JOIN pedidovenda pv ON pv.i_nrpedido = ipv.i_nrpedido
WHERE pv.f_faturou = 'S'
  AND date(pv.d_faturamento) BETWEEN %(di)s AND %(df)s
  AND ipv.n_qtdeseparada > 0
GROUP BY ipv.i_cdproduto, date_trunc('month', pv.d_faturamento)
"""


def buscar_ranking(empresa: str, data_inicial, data_final) -> list[dict]:
    """Uma linha por produto e mês dentro do período (DI e DF)."""
    with conectar(empresa) as con:
        return con.execute(SQL_RANKING, {"di": data_inicial, "df": data_final}).fetchall()


# Ranking por vendedor. O vínculo pedido x vendedor é a tabela pedvenda_vendedor, que tem linha por
# item (i_cditempedvenda) ou, quando vazio/0, por pedido inteiro. Casar pelo item evita repetir o
# item quando o pedido tem uma linha por item. Pedido sem vendedor entra como "Sem vendedor" (id 0).
SQL_VENDEDORES = """
SELECT COALESCE(pvv.i_cdvendedor, 0)                                AS vendedor_id,
       COALESCE(MAX(v.c_nome), 'Sem vendedor')                      AS nome,
       date_trunc('month', pv.d_faturamento)::date                  AS mes,
       SUM(ipv.n_qtdeseparada)                                      AS quantidade,
       SUM(ipv.n_prcvenda * ipv.n_qtdeseparada)                     AS valor,
       SUM(ipv.n_vlrcusto * ipv.n_qtdeseparada)                     AS custo,
       COUNT(DISTINCT pv.i_nrpedido)                                AS pedidos,
       COUNT(DISTINCT pv.i_cdcliente)                               AS clientes
FROM itempedvenda ipv
JOIN pedidovenda pv ON pv.i_nrpedido = ipv.i_nrpedido
LEFT JOIN pedvenda_vendedor pvv ON pvv.i_nrpedido = pv.i_nrpedido
       AND (pvv.i_cditempedvenda = ipv.i_cditempedvenda OR COALESCE(pvv.i_cditempedvenda, 0) = 0)
LEFT JOIN vendedor v ON v.i_cdvendedor = pvv.i_cdvendedor
WHERE pv.f_faturou = 'S'
  AND date(pv.d_faturamento) BETWEEN %(di)s AND %(df)s
  AND ipv.n_qtdeseparada > 0
GROUP BY COALESCE(pvv.i_cdvendedor, 0), date_trunc('month', pv.d_faturamento)
"""


def buscar_vendedores(empresa: str, data_inicial, data_final) -> list[dict]:
    """Uma linha por vendedor e mês dentro do período (DI e DF)."""
    with conectar(empresa) as con:
        return con.execute(SQL_VENDEDORES, {"di": data_inicial, "df": data_final}).fetchall()


# Resumo por cliente no período (DI e DF): primeira e última compra, pedidos e valor. Pedido sem cliente (balcão
# sem cadastro) fica de fora. Nome e telefone vêm de dados.cliente (c_nome, c_nomefantas, c_telefone).
SQL_CLIENTES = """
SELECT pv.i_cdcliente                                               AS cliente_id,
       MAX(c.c_nome)                                                AS nome,
       MAX(c.c_nomefantas)                                          AS fantasia,
       MAX(c.c_email)                                               AS email,
       MAX(c.c_telefone)                                            AS telefone,
       MIN(date(pv.d_faturamento))                                  AS primeira_compra,
       MAX(date(pv.d_faturamento))                                  AS ultima_compra,
       COUNT(DISTINCT pv.i_nrpedido)                                AS pedidos,
       SUM(ipv.n_prcvenda * ipv.n_qtdeseparada)                     AS valor,
       SUM(ipv.n_vlrcusto * ipv.n_qtdeseparada)                     AS custo
FROM itempedvenda ipv
JOIN pedidovenda pv ON pv.i_nrpedido = ipv.i_nrpedido
LEFT JOIN dados.cliente c ON c.i_cdcliente = pv.i_cdcliente
WHERE pv.f_faturou = 'S'
  AND pv.i_cdcliente IS NOT NULL
  AND date(pv.d_faturamento) BETWEEN %(di)s AND %(df)s
  AND ipv.n_qtdeseparada > 0
GROUP BY pv.i_cdcliente
"""


def buscar_clientes(empresa: str, data_inicial, data_final) -> list[dict]:
    """Uma linha por cliente que comprou dentro do período (DI e DF)."""
    with conectar(empresa) as con:
        return con.execute(SQL_CLIENTES, {"di": data_inicial, "df": data_final}).fetchall()
