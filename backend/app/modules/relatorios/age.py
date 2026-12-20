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
