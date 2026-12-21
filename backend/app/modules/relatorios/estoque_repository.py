"""Estoque parado e ruptura: cruzam o estoque do catálogo (produto) com as vendas mensais (ranking_mensal).
Tudo no Supabase, sem consultar o Age. SQL só aqui; textos do usuário vão sempre por parâmetro."""
from app.core.banco_sistema import conectar_sistema

# ─── Estoque parado: tem estoque e não vendeu nada desde o mês de corte ───
_PARADO = """
WITH vend AS (
    SELECT produto_id, SUM(quantidade) AS q FROM ranking_mensal
    WHERE empresa = %(empresa)s AND mes >= %(corte)s GROUP BY produto_id
), ult AS (
    SELECT produto_id, MAX(mes) AS ultima FROM ranking_mensal
    WHERE empresa = %(empresa)s AND quantidade > 0 GROUP BY produto_id
), base AS (
    SELECT p.id AS produto_id, p.cod_produto, p.cod_interno, p.nome, p.marca, p.categoria,
           p.estoque_imperatriz, p.estoque_maraba,
           (p.estoque_imperatriz + p.estoque_maraba) AS estoque_total,
           u.ultima AS ultima_venda, p.ultima_compra_data AS ultima_compra, p.ultima_compra_valor AS custo_unitario,
           (p.estoque_imperatriz + p.estoque_maraba) * p.ultima_compra_valor AS valor_parado
    FROM produto p
    LEFT JOIN vend v ON v.produto_id = p.id
    LEFT JOIN ult u ON u.produto_id = p.id
    WHERE p.empresa = %(empresa)s AND NOT p.brinde
      AND (p.estoque_imperatriz + p.estoque_maraba) > 0
      AND COALESCE(v.q, 0) <= 0
      AND (p.ultima_compra_data IS NULL OR p.ultima_compra_data < %(corte)s)  -- compra recente ainda não é "parado"
)
"""
_PARADO_LISTA = _PARADO + """
SELECT *, COUNT(*) OVER () AS total FROM base
WHERE (%(busca)s = '' OR nome ILIKE '%%' || %(busca)s || '%%' OR cod_produto ILIKE %(busca)s || '%%')
ORDER BY __ORDEM__, nome
LIMIT %(limite)s OFFSET %(deslocamento)s
"""
_PARADO_TOTAIS = _PARADO + """
SELECT COUNT(*) AS produtos, COALESCE(SUM(estoque_total), 0) AS unidades, COALESCE(SUM(valor_parado), 0) AS valor,
       COUNT(*) FILTER (WHERE valor_parado IS NULL) AS sem_custo
FROM base
"""
# Lista fechada: nunca vai texto do usuário para o SQL.
ORDENS_PARADO = {"valor": "valor_parado", "estoque": "estoque_total", "ultima_venda": "ultima_venda", "nome": "nome"}


def _ordem_parado(ordem: str, crescente: bool) -> str:
    coluna = ORDENS_PARADO.get(ordem, "valor_parado")
    if coluna == "ultima_venda":  # crescente = vendeu há mais tempo primeiro; "nunca" (nulo) é o mais antigo
        return "ultima_venda ASC NULLS FIRST" if crescente else "ultima_venda DESC NULLS LAST"
    return f"{coluna} {'ASC' if crescente else 'DESC'} NULLS LAST"


def parados(empresa, corte, busca, limite, deslocamento, ordem, crescente) -> list[dict]:
    consulta = _PARADO_LISTA.replace("__ORDEM__", _ordem_parado(ordem, crescente))
    with conectar_sistema() as con:
        return con.execute(consulta, {"empresa": empresa, "corte": corte, "busca": busca,
                                      "limite": limite, "deslocamento": deslocamento}).fetchall()


def totais_parados(empresa, corte) -> dict:
    with conectar_sistema() as con:
        return con.execute(_PARADO_TOTAIS, {"empresa": empresa, "corte": corte}).fetchone()


# ─── Ruptura: vende bem (nos últimos 3 meses fechados) e o disponível acabou ou vai acabar ───
_RUPTURA = """
WITH refs AS (
    SELECT mes FROM (SELECT DISTINCT mes FROM ranking_mensal
                     WHERE empresa = %(empresa)s AND mes < %(mes_corrente)s ORDER BY mes DESC LIMIT 3) m
), nref AS (SELECT COUNT(*) AS n FROM refs),
giro AS (
    SELECT produto_id, SUM(quantidade) / (SELECT n FROM nref) AS media, SUM(valor) / (SELECT n FROM nref) AS venda_media,
           COUNT(DISTINCT mes) FILTER (WHERE quantidade > 0) AS meses_venda
    FROM ranking_mensal WHERE empresa = %(empresa)s AND mes IN (SELECT mes FROM refs) GROUP BY produto_id
), base AS (
    SELECT p.id AS produto_id, p.cod_produto, p.cod_interno, p.nome, p.marca, p.categoria,
           g.media AS giro_mensal, g.venda_media AS venda_mensal,
           (p.estoque_imperatriz - p.reservado_imperatriz) AS disp_imperatriz,
           (p.estoque_maraba - p.reservado_maraba) AS disp_maraba,
           GREATEST((p.estoque_imperatriz - p.reservado_imperatriz) + (p.estoque_maraba - p.reservado_maraba), 0) AS disp_total,
           p.ultima_compra_data AS ultima_compra
    FROM produto p JOIN giro g ON g.produto_id = p.id
    WHERE p.empresa = %(empresa)s AND NOT p.brinde AND g.meses_venda >= 2 AND g.media >= 1   -- vende com regularidade
), situ AS (
    SELECT *, CASE WHEN disp_total > 0 THEN disp_total / (giro_mensal / 30.0) ELSE 0 END AS cobertura_dias,
           CASE WHEN disp_total <= 0 THEN 'zerado' ELSE 'baixo' END AS situacao
    FROM base
), alvo AS (
    SELECT * FROM situ WHERE disp_total <= 0 OR cobertura_dias <= %(dias)s
)
"""
_RUPTURA_LISTA = _RUPTURA + """
SELECT *, COUNT(*) OVER () AS total FROM alvo
WHERE (%(situacao)s = 'todos' OR situacao = %(situacao)s)
  AND (%(busca)s = '' OR nome ILIKE '%%' || %(busca)s || '%%' OR cod_produto ILIKE %(busca)s || '%%')
ORDER BY __ORDEM__, nome
LIMIT %(limite)s OFFSET %(deslocamento)s
"""
_RUPTURA_TOTAIS = _RUPTURA + """
SELECT COUNT(*) FILTER (WHERE situacao = 'zerado') AS zerados, COUNT(*) FILTER (WHERE situacao = 'baixo') AS baixos,
       COALESCE(SUM(venda_mensal) FILTER (WHERE situacao = 'zerado'), 0) AS venda_em_risco
FROM alvo
"""
_RUPTURA_MESES = "SELECT DISTINCT mes FROM ranking_mensal WHERE empresa = %s AND mes < %s ORDER BY mes DESC LIMIT 3"
ORDENS_RUPTURA = {"giro": "giro_mensal", "venda": "venda_mensal", "cobertura": "cobertura_dias", "nome": "nome"}


def _ordem_ruptura(ordem: str, crescente: bool) -> str:
    coluna = ORDENS_RUPTURA.get(ordem, "giro_mensal")
    return f"{coluna} {'ASC' if crescente else 'DESC'} NULLS LAST"


def ruptura(empresa, mes_corrente, dias, situacao, busca, limite, deslocamento, ordem, crescente) -> list[dict]:
    consulta = _RUPTURA_LISTA.replace("__ORDEM__", _ordem_ruptura(ordem, crescente))
    with conectar_sistema() as con:
        return con.execute(consulta, {"empresa": empresa, "mes_corrente": mes_corrente, "dias": dias, "situacao": situacao,
                                      "busca": busca, "limite": limite, "deslocamento": deslocamento}).fetchall()


def totais_ruptura(empresa, mes_corrente, dias) -> dict:
    with conectar_sistema() as con:
        return con.execute(_RUPTURA_TOTAIS, {"empresa": empresa, "mes_corrente": mes_corrente, "dias": dias}).fetchone()


def meses_base_ruptura(empresa, mes_corrente) -> list:
    with conectar_sistema() as con:
        return [r["mes"] for r in con.execute(_RUPTURA_MESES, (empresa, mes_corrente)).fetchall()]


def primeiro_mes(empresa):
    with conectar_sistema() as con:
        return con.execute("SELECT MIN(mes) AS mes FROM ranking_mensal WHERE empresa = %s", (empresa,)).fetchone()["mes"]
