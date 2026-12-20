"""Ranking mensal por vendedor guardado no Supabase (uma linha por empresa, vendedor e mês). SQL só aqui."""
from app.core.banco_sistema import conectar_sistema

ESQUEMA = """
CREATE TABLE IF NOT EXISTS ranking_vendedor_mensal (
    empresa     TEXT          NOT NULL,
    vendedor_id INTEGER       NOT NULL,
    nome        TEXT          NOT NULL,
    mes         DATE          NOT NULL,
    quantidade  NUMERIC(14,4) NOT NULL,
    valor       NUMERIC(14,2) NOT NULL,
    custo       NUMERIC(14,2) NOT NULL,
    pedidos     INTEGER       NOT NULL,
    clientes    INTEGER       NOT NULL,
    PRIMARY KEY (empresa, vendedor_id, mes)
);
CREATE INDEX IF NOT EXISTS ranking_vendedor_mes_idx ON ranking_vendedor_mensal (empresa, mes);
ALTER TABLE ranking_vendedor_mensal ENABLE ROW LEVEL SECURITY;
"""

UPSERT = """
INSERT INTO ranking_vendedor_mensal (empresa, vendedor_id, nome, mes, quantidade, valor, custo, pedidos, clientes)
VALUES (%(empresa)s, %(vendedor_id)s, %(nome)s, %(mes)s, %(quantidade)s, %(valor)s, %(custo)s, %(pedidos)s, %(clientes)s)
ON CONFLICT (empresa, vendedor_id, mes) DO UPDATE SET
    nome = EXCLUDED.nome, quantidade = EXCLUDED.quantidade, valor = EXCLUDED.valor, custo = EXCLUDED.custo,
    pedidos = EXCLUDED.pedidos, clientes = EXCLUDED.clientes
"""

# Posição sempre pelo ranking do mês na coluna escolhida; a variação compara o VALOR vendido com o mês anterior.
CONSULTA = """
WITH atual AS (
    SELECT r.vendedor_id, r.nome, r.quantidade, r.valor, r.custo, r.pedidos, r.clientes,
           RANK() OVER (ORDER BY __METRICA__ DESC, r.valor DESC, r.vendedor_id) AS posicao
    FROM ranking_vendedor_mensal r WHERE r.empresa = %(empresa)s AND r.mes = %(mes)s
), anterior AS (
    SELECT r.vendedor_id, r.valor,
           RANK() OVER (ORDER BY __METRICA__ DESC, r.valor DESC, r.vendedor_id) AS posicao
    FROM ranking_vendedor_mensal r WHERE r.empresa = %(empresa)s AND r.mes = %(mes_anterior)s
)
SELECT a.posicao, a.vendedor_id, a.nome, a.quantidade, a.valor, a.custo, a.pedidos, a.clientes,
       b.valor AS valor_anterior, b.posicao AS posicao_anterior
FROM atual a
LEFT JOIN anterior b ON b.vendedor_id = a.vendedor_id
ORDER BY __ORDEM__, a.nome
"""

METRICAS = {"valor": "r.valor", "lucro": "(r.valor - r.custo)", "pedidos": "r.pedidos"}
ORDENS = ("valor", "lucro", "pedidos", "variacao")
_VARIACAO = "CASE WHEN b.valor > 0 THEN (a.valor - b.valor) / b.valor END"
MESES = "SELECT DISTINCT mes FROM ranking_vendedor_mensal WHERE empresa = %s ORDER BY mes DESC"


def consulta(ordem: str, crescente: bool) -> str:
    metrica = METRICAS.get(ordem, METRICAS["valor"])  # variação usa o ranking por valor
    sentido = "ASC" if crescente else "DESC"
    if ordem == "variacao":
        ordenar = f"{_VARIACAO} {sentido} NULLS LAST, a.posicao"
    else:
        ordenar = f"a.posicao {'DESC' if crescente else 'ASC'}"
    return CONSULTA.replace("__METRICA__", metrica).replace("__ORDEM__", ordenar)


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def gravar(empresa: str, linhas: list[dict], meses: list) -> None:
    """Troca os meses lidos por inteiro (vendedor que deixou de vender no mês some)."""
    with conectar_sistema() as con:
        with con.cursor() as cur:
            cur.execute("DELETE FROM ranking_vendedor_mensal WHERE empresa = %s AND mes = ANY(%s)", (empresa, meses))
            cur.executemany(UPSERT, [{**l, "empresa": empresa} for l in linhas])


def meses(empresa: str) -> list:
    with conectar_sistema() as con:
        return [r["mes"] for r in con.execute(MESES, (empresa,)).fetchall()]


def ranking(empresa, mes, mes_anterior, ordem="valor", crescente=False) -> list[dict]:
    if ordem not in ORDENS:
        ordem = "valor"
    with conectar_sistema() as con:
        return con.execute(consulta(ordem, crescente), {"empresa": empresa, "mes": mes, "mes_anterior": mes_anterior}).fetchall()
