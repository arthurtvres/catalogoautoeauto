"""Confere no AGE as tabelas que o catálogo vai usar (só leitura, poucos dados).
Grava o resultado em conferir_age.txt.

Rodar: python -m app.scripts.conferir_age
"""
from pathlib import Path

from app.core.database import conectar

CONSULTAS = {
    "listas de preco": """
        SELECT i_cdlista_preco, c_descricao, d_inicio, d_vencimento
        FROM lista_preco ORDER BY 1""",
    "locais de estoque": """
        SELECT i_cdlocal_estoque, i_cdempresa, c_nome, f_estoquevenda
        FROM local_estoque ORDER BY 1""",
    "produto de exemplo (JSON antigo: codInterno 1126, codProduto 0100009013)": """
        SELECT i_cdproduto, c_codigo, c_codigoreduzido, c_cdmontadora, c_cdbarras,
               c_descricao, c_aplicacao, i_cdmarca, i_cdgrupo, i_cdlinha,
               c_arqfoto, f_situacao, f_excluido, f_vendabloq
        FROM produto
        WHERE c_codigo = '0100009013' OR i_cdproduto = 1126 OR c_codigoreduzido = '1126'
        LIMIT 5""",
    "produtos por situacao": """
        SELECT f_situacao, f_excluido, f_vendabloq, f_servico, count(*) AS qtd
        FROM produto GROUP BY 1, 2, 3, 4 ORDER BY count(*) DESC""",
    "precos na lista 1": """
        SELECT count(*) AS linhas, count(DISTINCT i_cdproduto) AS produtos,
               min(n_precovenda) AS menor, max(n_precovenda) AS maior
        FROM preco WHERE i_cdlista_preco = 1""",
    "estoque por local": """
        SELECT i_cdlocal_estoque, count(*) AS linhas, sum(n_qtdestoque) AS qtd
        FROM estoque GROUP BY 1 ORDER BY 1""",
    "marcas e grupos (quantidade)": """
        SELECT (SELECT count(*) FROM marca_produto) AS marcas,
               (SELECT count(*) FROM grupoproduto) AS grupos,
               (SELECT count(*) FROM linhaproduto) AS linhas""",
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
    caminho = Path("conferir_age.txt")
    caminho.write_text("\n".join(saida), encoding="utf-8")
    print(f"Pronto: {caminho.resolve()}")


if __name__ == "__main__":
    main()
