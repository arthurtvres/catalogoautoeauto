"""Descobre no AGE onde estão a data e o valor da ÚLTIMA COMPRA de cada produto
(só leitura, poucos dados). Grava o resultado em conferir_compras.txt.

Rodar (dentro de backend, com o .env apontando para o Age):
    python -m app.scripts.conferir_compras
"""
from pathlib import Path

from app.core.database import conectar

ATIVO = "p.f_situacao = 'A' AND p.f_excluido = 'N' AND p.f_vendabloq = 'N' AND p.f_servico = 'N'"

# Última entrada de cada produto (a mais recente por data de entrada da nota)
ULT = """
WITH ult AS (
  SELECT DISTINCT ON (i.i_cdproduto)
         i.i_cdproduto, n.d_entrada, n.d_emissao, n.i_nrnf, n.f_fechado, n.i_cdempresa,
         n.i_cdparceiro, n.i_cfop AS cfop_nota, i.i_cfop AS cfop_item,
         i.n_prcunitario, i.n_prcunitarioembalagem, i.n_quantidade,
         i.n_qtd_de_embalagem, i.n_qtd_dentro_embalagem, i.n_vlrtot, i.n_vlripi,
         i.n_vlricmssubst, i.n_vlrfrete, i.n_vlrdesc
  FROM itemnfentrada i
  JOIN nfentrada n ON n.i_cdnfentrada = i.i_cdnfentrada
  ORDER BY i.i_cdproduto, n.d_entrada DESC, n.i_cdnfentrada DESC
)
"""

CONSULTAS = {
    "colunas das tabelas de apoio (nome/cfop)": """
        SELECT table_name, string_agg(column_name, ', ' ORDER BY ordinal_position) AS colunas
        FROM information_schema.columns
        WHERE table_schema = 'dados' AND table_name IN ('fornecedor', 'parceiro', 'classcfop', 'opfiscal')
        GROUP BY table_name""",
    "produto: campos de ultima compra do proprio cadastro (ativos)": f"""
        SELECT count(*) AS ativos,
               count(*) FILTER (WHERE p.d_ultcompra IS NOT NULL) AS com_data,
               count(*) FILTER (WHERE p.n_ultimoprecocompra > 0) AS com_preco,
               count(*) FILTER (WHERE p.i_cdultimofornecedor IS NOT NULL) AS com_fornecedor,
               min(p.d_ultcompra) AS data_mais_antiga, max(p.d_ultcompra) AS data_mais_recente
        FROM produto p WHERE {ATIVO}""",
    "notas de entrada (resumo)": """
        SELECT count(*) AS notas, min(d_entrada) AS primeira, max(d_entrada) AS ultima,
               count(*) FILTER (WHERE f_fechado = 'S') AS fechadas_S,
               count(*) FILTER (WHERE f_fechado <> 'S' OR f_fechado IS NULL) AS outras
        FROM nfentrada""",
    "notas de entrada por empresa": """
        SELECT i_cdempresa, count(*) AS notas, max(d_entrada) AS ultima
        FROM nfentrada GROUP BY 1 ORDER BY 1""",
    "CFOP das notas de entrada (todas)": """
        SELECT i_cfop, count(*) AS notas, max(d_entrada) AS ultima
        FROM nfentrada GROUP BY 1 ORDER BY 2 DESC LIMIT 25""",
    "CFOP das notas de entrada (ultimos 12 meses)": """
        SELECT i_cfop, count(*) AS notas
        FROM nfentrada WHERE d_entrada > now() - interval '12 months'
        GROUP BY 1 ORDER BY 2 DESC LIMIT 25""",
    "custo_produto_empresa por empresa": """
        SELECT i_cdempresa, count(*) AS linhas,
               count(*) FILTER (WHERE n_ultimoprecocompra > 0) AS com_preco_ultima_compra
        FROM custo_produto_empresa GROUP BY 1 ORDER BY 1""",
    "produtos ativos SEM nenhuma entrada em itemnfentrada": f"""
        SELECT count(*) AS sem_entrada,
               count(*) FILTER (WHERE p.d_ultcompra IS NOT NULL) AS mesmo_assim_tem_d_ultcompra
        FROM produto p
        WHERE {ATIVO}
          AND NOT EXISTS (SELECT 1 FROM itemnfentrada i WHERE i.i_cdproduto = p.i_cdproduto)""",
    "concordancia: cadastro do produto x ultima entrada de verdade": ULT + f"""
        SELECT count(*) AS ativos_com_entrada,
               count(*) FILTER (WHERE p.d_ultcompra IS NULL) AS produto_sem_data,
               count(*) FILTER (WHERE p.d_ultcompra = u.d_entrada::date) AS data_igual,
               count(*) FILTER (WHERE abs(p.d_ultcompra - u.d_entrada::date) <= 3) AS data_ate_3_dias,
               count(*) FILTER (WHERE abs(p.n_ultimoprecocompra - u.n_prcunitario) < 0.01) AS preco_igual_unitario,
               count(*) FILTER (WHERE abs(p.n_ultimoprecocompra - u.n_prcunitarioembalagem) < 0.01) AS preco_igual_embalagem,
               count(*) FILTER (WHERE u.f_fechado = 'S') AS ultima_nota_fechada
        FROM produto p JOIN ult u ON u.i_cdproduto = p.i_cdproduto
        WHERE {ATIVO}""",
    "amostra de 15 produtos ativos com estoque (cadastro x ultima entrada)": ULT + f"""
        SELECT p.c_codigo, left(p.c_descricao, 28) AS nome,
               p.d_ultcompra AS prod_data, p.n_ultimoprecocompra AS prod_preco,
               p.i_cdultimofornecedor AS prod_forn,
               u.d_entrada AS nf_entrada, u.i_nrnf, u.f_fechado, u.i_cdempresa AS nf_emp,
               u.i_cdparceiro AS nf_forn, u.cfop_nota, u.cfop_item,
               u.n_prcunitario, u.n_prcunitarioembalagem, u.n_quantidade,
               u.n_qtd_de_embalagem, u.n_qtd_dentro_embalagem, u.n_vlrtot,
               u.n_vlripi, u.n_vlricmssubst, u.n_vlrfrete, u.n_vlrdesc
        FROM produto p JOIN ult u ON u.i_cdproduto = p.i_cdproduto
        WHERE {ATIVO}
          AND EXISTS (SELECT 1 FROM estoque e WHERE e.i_cdproduto = p.i_cdproduto AND e.n_qtdestoque > 0)
        ORDER BY random() LIMIT 15""",
    "10 produtos onde a DATA do cadastro difere da ultima entrada": ULT + f"""
        SELECT p.c_codigo, left(p.c_descricao, 28) AS nome, p.d_ultcompra AS prod_data,
               u.d_entrada::date AS nf_entrada, u.cfop_nota, u.f_fechado, u.i_cdempresa AS nf_emp
        FROM produto p JOIN ult u ON u.i_cdproduto = p.i_cdproduto
        WHERE {ATIVO} AND p.d_ultcompra IS DISTINCT FROM u.d_entrada::date
        ORDER BY random() LIMIT 10""",
    "historico de entradas do produto de exemplo 0100009013": """
        SELECT n.d_entrada::date AS entrada, n.i_nrnf, n.f_fechado, n.i_cdempresa AS emp,
               n.i_cdparceiro AS forn, n.i_cfop AS cfop_nota, i.i_cfop AS cfop_item,
               i.n_quantidade, i.n_prcunitario, i.n_prcunitarioembalagem, i.n_vlrtot
        FROM itemnfentrada i
        JOIN nfentrada n ON n.i_cdnfentrada = i.i_cdnfentrada
        JOIN produto p ON p.i_cdproduto = i.i_cdproduto
        WHERE p.c_codigo = '0100009013'
        ORDER BY n.d_entrada DESC LIMIT 8""",
    "nome de fornecedor (3 linhas de parceiro, se a coluna existir)": """
        SELECT i_cdparceiro, c_nome FROM parceiro ORDER BY i_cdparceiro LIMIT 3""",
}


def main():
    saida = []
    with conectar() as con:
        for titulo, sql in CONSULTAS.items():
            saida.append(f"== {titulo} ==")
            try:
                for linha in con.execute(sql).fetchall():
                    saida.append(str(dict(linha)))
            except Exception as erro:
                con.rollback()
                saida.append(f"ERRO: {erro}")
            saida.append("")
    caminho = Path("conferir_compras.txt")
    caminho.write_text("\n".join(saida), encoding="utf-8")
    print(f"Pronto: {caminho.resolve()}")


if __name__ == "__main__":
    main()
