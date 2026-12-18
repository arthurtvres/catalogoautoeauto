"""Roda a consulta de produtos no AGE e mostra um resumo (nada é gravado).
Grava teste_consulta_age.txt.

Rodar: python -m app.scripts.testar_consulta_age
"""
from pathlib import Path

from app.core.database import conectar
from app.modules.produtos.age import buscar_produtos


def main():
    produtos = buscar_produtos()
    saida = [f"Produtos ativos: {len(produtos)}"]

    saida.append(f"Sem preço ou 0 (Imperatriz, lista 1): {sum(1 for p in produtos if not p['preco_imperatriz'])}")
    saida.append(f"Sem preço ou 0 (Marabá, lista 2): {sum(1 for p in produtos if not p['preco_maraba'])}")
    saida.append(f"Preço diferente entre as lojas: {sum(1 for p in produtos if p['preco_imperatriz'] and p['preco_maraba'] and p['preco_imperatriz'] != p['preco_maraba'])}")
    sem_marca = sum(1 for p in produtos if not p["marca"])
    sem_grupo = sum(1 for p in produtos if not p["categoria"])
    saida.append(f"Sem marca: {sem_marca} | Sem categoria: {sem_grupo}")
    com_estoque = sum(1 for p in produtos if p["estoque_imperatriz"] > 0 or p["estoque_maraba"] > 0)
    saida.append(f"Com estoque em alguma loja: {com_estoque}")

    saida.append("\n== 5 MAIORES PREÇOS (conferir se tem erro de cadastro) ==")
    for p in sorted(produtos, key=lambda x: x["preco_imperatriz"] or 0, reverse=True)[:5]:
        saida.append(f"{p['cod_produto']} | {p['nome']} | R$ {p['preco_imperatriz']}")

    saida.append("\n== 5 PRODUTOS DE EXEMPLO ==")
    for p in produtos[:5]:
        saida.append(str({k: (str(v) if v is not None else None) for k, v in p.items()}))

    with conectar() as con:
        saida.append("\n== GRUPOS: tipos e raízes ==")
        for r in con.execute(
            "SELECT f_sinteticoanalitico, count(*) AS qtd FROM grupoproduto GROUP BY 1"
        ).fetchall():
            saida.append(str(dict(r)))
        for r in con.execute(
            """SELECT i_cdgrupo, c_cdgrupo, c_descricao, c_cdcomplgrupo, c_cdcomplgrupopai,
                      f_sinteticoanalitico
               FROM grupoproduto
               WHERE c_cdcomplgrupopai IS NULL OR c_cdcomplgrupopai = ''
               ORDER BY c_descricao LIMIT 40"""
        ).fetchall():
            saida.append(str(dict(r)))

    caminho = Path("teste_consulta_age.txt")
    caminho.write_text("\n".join(saida), encoding="utf-8")
    print(f"Pronto: {caminho.resolve()}")


if __name__ == "__main__":
    main()
