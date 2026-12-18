"""Confere a árvore de grupos do AGE (vira as categorias do catálogo).
Só leitura. Grava conferir_grupos.txt.

Rodar: python -m app.scripts.conferir_grupos
"""
from pathlib import Path

from app.core.database import conectar

ARVORE = """
WITH RECURSIVE arvore AS (
  SELECT i_cdgrupo, c_cdcomplgrupo, c_cdcomplgrupopai, c_descricao,
         i_cdgrupo AS raiz_id, c_descricao AS raiz, 0 AS nivel
  FROM grupoproduto
  WHERE c_cdcomplgrupopai IS NULL OR c_cdcomplgrupopai = ''
  UNION ALL
  SELECT g.i_cdgrupo, g.c_cdcomplgrupo, g.c_cdcomplgrupopai, g.c_descricao,
         a.raiz_id, a.raiz, a.nivel + 1
  FROM grupoproduto g
  JOIN arvore a ON g.c_cdcomplgrupopai = a.c_cdcomplgrupo
  WHERE a.nivel < 10
)
"""

ATIVO = "p.f_situacao='A' AND p.f_excluido='N' AND p.f_vendabloq='N' AND p.f_servico='N'"

CONSULTAS = {
    "grupos por nivel na arvore": ARVORE + "SELECT nivel, count(*) AS qtd FROM arvore GROUP BY 1 ORDER BY 1",
    "grupos duplicados na arvore (deve ser 0)": ARVORE
    + "SELECT count(*) - count(DISTINCT i_cdgrupo) AS duplicados FROM arvore",
    "grupos fora da arvore": ARVORE
    + "SELECT count(*) AS orfaos FROM grupoproduto WHERE i_cdgrupo NOT IN (SELECT i_cdgrupo FROM arvore)",
    "produtos ativos cujo grupo esta fora da arvore": ARVORE
    + f"SELECT count(*) AS qtd FROM produto p WHERE {ATIVO} AND p.i_cdgrupo NOT IN (SELECT i_cdgrupo FROM arvore)",
    "categorias (raiz) com produtos ativos": ARVORE
    + f"SELECT count(DISTINCT a.raiz_id) AS categorias FROM produto p JOIN arvore a ON a.i_cdgrupo = p.i_cdgrupo WHERE {ATIVO}",
    "40 maiores categorias (raiz) por produtos ativos": ARVORE
    + f"""SELECT a.raiz_id, a.raiz, count(*) AS produtos
          FROM produto p JOIN arvore a ON a.i_cdgrupo = p.i_cdgrupo
          WHERE {ATIVO} GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 40""",
    "exemplos grupo do produto -> categoria raiz": ARVORE
    + f"""SELECT DISTINCT a.i_cdgrupo, a.c_descricao AS grupo, a.nivel, a.raiz
          FROM produto p JOIN arvore a ON a.i_cdgrupo = p.i_cdgrupo
          WHERE {ATIVO} ORDER BY a.i_cdgrupo LIMIT 25""",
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
    caminho = Path("conferir_grupos.txt")
    caminho.write_text("\n".join(saida), encoding="utf-8")
    print(f"Pronto: {caminho.resolve()}")


if __name__ == "__main__":
    main()
