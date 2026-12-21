"""Ranking mensal guardado no Supabase: uma linha por empresa, produto e mês (poucos dados)."""
from app.core.banco_sistema import conectar_sistema

ESQUEMA = """
CREATE TABLE IF NOT EXISTS ranking_mensal (
    empresa    TEXT          NOT NULL,
    produto_id INTEGER       NOT NULL,
    mes        DATE          NOT NULL,
    quantidade NUMERIC(14,4) NOT NULL,
    valor      NUMERIC(14,2) NOT NULL,
    custo      NUMERIC(14,2) NOT NULL,
    clientes   INTEGER       NOT NULL,
    pedidos    INTEGER       NOT NULL,
    PRIMARY KEY (empresa, produto_id, mes)
);
CREATE INDEX IF NOT EXISTS ranking_mensal_mes_idx ON ranking_mensal (empresa, mes);
ALTER TABLE ranking_mensal ENABLE ROW LEVEL SECURITY;
"""

UPSERT = """
INSERT INTO ranking_mensal (empresa, produto_id, mes, quantidade, valor, custo, clientes, pedidos)
VALUES (%(empresa)s, %(produto_id)s, %(mes)s, %(quantidade)s, %(valor)s, %(custo)s, %(clientes)s, %(pedidos)s)
ON CONFLICT (empresa, produto_id, mes) DO UPDATE SET
    quantidade = EXCLUDED.quantidade, valor = EXCLUDED.valor, custo = EXCLUDED.custo,
    clientes = EXCLUDED.clientes, pedidos = EXCLUDED.pedidos
"""

# Ranking do mês (posição por quantidade) já com o mês anterior ao lado.
CONSULTA = """
WITH atual AS (
    SELECT r.produto_id, r.quantidade, r.valor, r.custo, r.clientes, r.pedidos,
           RANK() OVER (ORDER BY __METRICA__ DESC, r.quantidade DESC, r.produto_id) AS posicao
    FROM ranking_mensal r WHERE r.empresa = %(empresa)s AND r.mes = %(mes)s
      AND NOT EXISTS (SELECT 1 FROM produto pb WHERE pb.empresa = r.empresa AND pb.id = r.produto_id AND pb.brinde)
), anterior AS (
    SELECT r.produto_id, r.quantidade,
           RANK() OVER (ORDER BY __METRICA__ DESC, r.quantidade DESC, r.produto_id) AS posicao
    FROM ranking_mensal r WHERE r.empresa = %(empresa)s AND r.mes = %(mes_anterior)s
      AND NOT EXISTS (SELECT 1 FROM produto pb WHERE pb.empresa = r.empresa AND pb.id = r.produto_id AND pb.brinde)
)
SELECT a.posicao, a.produto_id, p.cod_produto, p.cod_interno, p.nome, p.marca, p.categoria,
       a.quantidade, a.valor, a.custo, a.clientes, a.pedidos,
       b.quantidade AS quantidade_anterior, b.posicao AS posicao_anterior,
       COUNT(*) OVER () AS total
FROM atual a
LEFT JOIN produto p ON p.empresa = %(empresa)s AND p.id = a.produto_id
LEFT JOIN anterior b ON b.produto_id = a.produto_id
WHERE (%(busca)s = '' OR p.nome ILIKE '%%' || %(busca)s || '%%' OR p.cod_produto ILIKE %(busca)s || '%%')
ORDER BY __ORDEM__, p.nome
LIMIT %(limite)s OFFSET %(deslocamento)s
"""

TOTAIS = "SELECT COALESCE(SUM(valor), 0) AS valor, COALESCE(SUM(custo), 0) AS custo FROM ranking_mensal WHERE empresa = %s AND mes = %s"

MESES = "SELECT DISTINCT mes FROM ranking_mensal WHERE empresa = %s ORDER BY mes DESC"


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def gravar(empresa: str, linhas: list[dict], meses: list) -> None:
    """Troca os meses lidos por inteiro (produto que deixou de vender no mês some)."""
    with conectar_sistema() as con:
        with con.cursor() as cur:
            cur.execute("DELETE FROM ranking_mensal WHERE empresa = %s AND mes = ANY(%s)", (empresa, meses))
            cur.executemany(UPSERT, [{**l, "empresa": empresa} for l in linhas])


def meses(empresa: str) -> list:
    with conectar_sistema() as con:
        return [r["mes"] for r in con.execute(MESES, (empresa,)).fetchall()]


# Colunas que o usuário pode ordenar (lista fechada: nunca vai texto do usuário para o SQL).
METRICAS = {"quantidade": "r.quantidade", "valor": "r.valor", "lucro": "(r.valor - r.custo)",
            "margem": "COALESCE((r.valor - r.custo) / NULLIF(r.valor, 0), -1)"}  # sem venda em R$: vai para o fim
ORDENS = ("quantidade", "valor", "lucro", "margem", "variacao")
_VARIACAO = "CASE WHEN b.quantidade > 0 THEN (a.quantidade - b.quantidade) / b.quantidade END"


def _consulta(ordem: str, crescente: bool) -> str:
    # A posição é sempre o ranking do mês pela coluna escolhida (variação usa a quantidade).
    metrica = METRICAS.get(ordem, METRICAS["quantidade"])
    sentido = "ASC" if crescente else "DESC"
    if ordem == "variacao":
        ordenar = f"{_VARIACAO} {sentido} NULLS LAST, a.posicao"
    else:
        ordenar = f"a.posicao {'DESC' if crescente else 'ASC'}"
    return CONSULTA.replace("__METRICA__", metrica).replace("__ORDEM__", ordenar)


def ranking(empresa, mes, mes_anterior, busca, limite, deslocamento, ordem="quantidade", crescente=False) -> list[dict]:
    if ordem not in ORDENS:
        ordem = "quantidade"
    with conectar_sistema() as con:
        return con.execute(_consulta(ordem, crescente), {
            "empresa": empresa, "mes": mes, "mes_anterior": mes_anterior,
            "busca": busca, "limite": limite, "deslocamento": deslocamento,
        }).fetchall()


def totais(empresa, mes) -> dict:
    with conectar_sistema() as con:
        return con.execute(TOTAIS, (empresa, mes)).fetchone()
