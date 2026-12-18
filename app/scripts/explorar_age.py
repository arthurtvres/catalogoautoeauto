"""Lista só a ESTRUTURA (nomes, sem dados) das tabelas do AGE ligadas a
produto, preço e estoque, e grava em age_estrutura.txt.

Rodar (na pasta do projeto, com o .venv ligado):
    python -m app.scripts.explorar_age
"""
from collections import defaultdict
from pathlib import Path

from app.core.database import conectar

PADROES_TABELA = ["produto", "preco", "lista", "estoque", "saldo", "grupo",
                  "marca", "fabric", "unidade", "barra", "aplic", "categoria"]
PADROES_COLUNA = ["preco", "vrvenda", "estoque", "saldo"]

SQL = """
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'dados'
ORDER BY table_name, ordinal_position
"""


def main():
    with conectar() as con:
        linhas = con.execute(SQL).fetchall()

    tabelas = defaultdict(list)
    for linha in linhas:
        tabelas[linha["table_name"]].append((linha["column_name"], linha["data_type"]))

    def interessa(nome, colunas):
        if any(p in nome.lower() for p in PADROES_TABELA):
            return True
        return any(p in c.lower() for c, _ in colunas for p in PADROES_COLUNA)

    saida = [f"Tabelas no schema dados: {len(tabelas)}", ""]
    saida.append("== TODAS AS TABELAS (só nomes) ==")
    saida.append(", ".join(sorted(tabelas)))
    saida.append("")
    saida.append("== TABELAS DE INTERESSE (colunas) ==")
    for nome in sorted(tabelas):
        if interessa(nome, tabelas[nome]):
            saida.append(f"\n[{nome}]")
            saida.extend(f"  {c}  {t}" for c, t in tabelas[nome])

    caminho = Path("age_estrutura.txt")
    caminho.write_text("\n".join(saida), encoding="utf-8")
    print(f"Pronto: {caminho.resolve()}")


if __name__ == "__main__":
    main()
