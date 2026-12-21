"""Resumo por cliente guardado no Supabase (uma linha por empresa e cliente, janela de 13 meses). SQL só aqui."""
from app.core.banco_sistema import conectar_sistema

ESQUEMA = """
CREATE TABLE IF NOT EXISTS cliente_resumo (
    empresa         TEXT          NOT NULL,
    cliente_id      INTEGER       NOT NULL,
    nome            TEXT,
    fantasia        TEXT,
    email           TEXT,
    telefone        TEXT,
    primeira_compra DATE          NOT NULL,
    ultima_compra   DATE          NOT NULL,
    pedidos         INTEGER       NOT NULL,
    valor           NUMERIC(14,2) NOT NULL,
    custo           NUMERIC(14,2) NOT NULL,
    PRIMARY KEY (empresa, cliente_id)
);
CREATE INDEX IF NOT EXISTS cliente_resumo_ultima_idx ON cliente_resumo (empresa, ultima_compra);
ALTER TABLE cliente_resumo ADD COLUMN IF NOT EXISTS email TEXT;
ALTER TABLE cliente_resumo ENABLE ROW LEVEL SECURITY;
"""

INSERIR = """
INSERT INTO cliente_resumo (empresa, cliente_id, nome, fantasia, email, telefone, primeira_compra, ultima_compra, pedidos, valor, custo)
VALUES (%(empresa)s, %(cliente_id)s, %(nome)s, %(fantasia)s, %(email)s, %(telefone)s, %(primeira_compra)s, %(ultima_compra)s, %(pedidos)s, %(valor)s, %(custo)s)
"""

# Clientes cuja última compra é de `corte` para trás e que têm pelo menos `pedidos_min` pedidos no período.
_BASE = """
FROM cliente_resumo
WHERE empresa = %(empresa)s AND ultima_compra <= %(corte)s AND pedidos >= %(pedidos_min)s
  AND (%(busca)s = '' OR nome ILIKE '%%' || %(busca)s || '%%' OR fantasia ILIKE '%%' || %(busca)s || '%%'
       OR email ILIKE '%%' || %(busca)s || '%%' OR telefone LIKE '%%' || %(busca)s || '%%')
"""

LISTA = """
SELECT cliente_id, nome, fantasia, email, telefone, primeira_compra, ultima_compra, pedidos, valor, COUNT(*) OVER () AS total
""" + _BASE + """
ORDER BY __ORDEM__
LIMIT %(limite)s OFFSET %(deslocamento)s
"""

TOTAIS = "SELECT COUNT(*) AS clientes, COALESCE(SUM(valor), 0) AS valor " + _BASE

# Lista fechada: nunca vai texto do usuário para o SQL. "dias" = mais tempo sem comprar primeiro = última compra mais antiga.
ORDENS = {"valor": "valor", "pedidos": "pedidos", "dias": "ultima_compra",
          "nome": "LOWER(COALESCE(NULLIF(fantasia, ''), nome, ''))"}
_PADRAO_DESC = {"valor": True, "pedidos": True, "dias": False, "nome": False}  # sentido do "mais" para cada coluna


def _ordem(ordem: str, crescente: bool) -> str:
    if ordem not in ORDENS:
        ordem = "valor"
    desc = _PADRAO_DESC[ordem] != crescente  # crescente inverte o sentido natural
    return f"{ORDENS[ordem]} {'DESC' if desc else 'ASC'} NULLS LAST, cliente_id"


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def gravar(empresa: str, linhas: list[dict]) -> None:
    """Troca o resumo da empresa por inteiro (cliente que saiu da janela de 13 meses some)."""
    with conectar_sistema() as con:
        with con.cursor() as cur:
            cur.execute("DELETE FROM cliente_resumo WHERE empresa = %s", (empresa,))
            cur.executemany(INSERIR, [{**l, "empresa": empresa} for l in linhas])


def tem_dados(empresa: str) -> bool:
    """False antes da primeira sincronização com clientes (a tabela só nasce nela)."""
    with conectar_sistema() as con:
        if not con.execute("SELECT to_regclass('cliente_resumo') IS NOT NULL AS ok").fetchone()["ok"]:
            return False
        return bool(con.execute("SELECT EXISTS (SELECT 1 FROM cliente_resumo WHERE empresa = %s) AS ok", (empresa,)).fetchone()["ok"])


def desde(empresa: str):
    with conectar_sistema() as con:
        return con.execute("SELECT MIN(primeira_compra) AS d FROM cliente_resumo WHERE empresa = %s", (empresa,)).fetchone()["d"]


def _params(empresa, corte, pedidos_min, busca) -> dict:
    return {"empresa": empresa, "corte": corte, "pedidos_min": pedidos_min, "busca": busca}


def parados(empresa, corte, pedidos_min, busca, limite, deslocamento, ordem="valor", crescente=False) -> list[dict]:
    sql = LISTA.replace("__ORDEM__", _ordem(ordem, crescente))
    with conectar_sistema() as con:
        return con.execute(sql, {**_params(empresa, corte, pedidos_min, busca), "limite": limite, "deslocamento": deslocamento}).fetchall()


def totais(empresa, corte, pedidos_min, busca) -> dict:
    with conectar_sistema() as con:
        return con.execute(TOTAIS, _params(empresa, corte, pedidos_min, busca)).fetchone()
