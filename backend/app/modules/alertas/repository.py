"""Alertas de cadastro: SQL só nas tabelas do catálogo (produto). A ruptura vem do relatório de ruptura."""
from app.core.banco_sistema import conectar_sistema

# Estoque positivo numa loja e preço zerado/vazio nessa mesma loja (Marabá só conta onde a empresa tem a loja).
SEM_PRECO = """
SELECT id AS produto_id, cod_produto, nome, marca, estoque_imperatriz, estoque_maraba,
       COUNT(*) OVER () AS total
FROM produto
WHERE empresa = %s AND NOT brinde
  AND ((estoque_imperatriz > 0 AND COALESCE(preco_imperatriz, 0) <= 0)
       OR (%s AND estoque_maraba > 0 AND COALESCE(preco_maraba, 0) <= 0))
ORDER BY (estoque_imperatriz + estoque_maraba) DESC, nome
LIMIT %s
"""

# Tem estoque, mas o Age não tem custo (última compra) do produto: lucro e valor parado ficam errados.
SEM_CUSTO = """
SELECT id AS produto_id, cod_produto, nome, marca, estoque_imperatriz, estoque_maraba,
       COUNT(*) OVER () AS total
FROM produto
WHERE empresa = %s AND NOT brinde
  AND (estoque_imperatriz + estoque_maraba) > 0
  AND COALESCE(ultima_compra_valor, 0) <= 0
ORDER BY (estoque_imperatriz + estoque_maraba) DESC, nome
LIMIT %s
"""


def sem_preco(empresa: str, tem_maraba: bool, limite: int) -> list[dict]:
    with conectar_sistema() as con:
        return con.execute(SEM_PRECO, (empresa, tem_maraba, limite)).fetchall()


def sem_custo(empresa: str, limite: int) -> list[dict]:
    with conectar_sistema() as con:
        return con.execute(SEM_CUSTO, (empresa, limite)).fetchall()
