"""Leitura do catálogo no Supabase (a gravação fica em repository.py)."""
from app.core import empresas
from app.core.banco_sistema import conectar_sistema
from app.modules.produtos import veiculos

DISP_IMP = "GREATEST(estoque_imperatriz - reservado_imperatriz, 0)"
DISP_MAR = "GREATEST(estoque_maraba - reservado_maraba, 0)"

COLUNAS = f"""
    empresa, id, cod_interno, cod_produto, nome, aplicacao, ref_montadora, codigo_barras,
    marca_id, marca, categoria_id, categoria, grupo_id, grupo, unidade, qtd_embalagem, foto_url,
    ultima_compra_data, ultima_compra_valor,
    preco_imperatriz, estoque_imperatriz, reservado_imperatriz, {DISP_IMP} AS disponivel_imperatriz,
    preco_maraba, estoque_maraba, reservado_maraba, {DISP_MAR} AS disponivel_maraba
"""

# Tudo que o vendedor pode digitar na busca
TEXTO_BUSCA = "concat_ws(' ', nome, cod_produto, cod_interno, marca, aplicacao, ref_montadora, codigo_barras)"


def _escapar_like(termo: str) -> str:
    return termo.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


# Busca "parecida" (tolera erro de digitação). 0 a 1; quanto menor, mais solto.
LIMIAR_PARECIDO = 0.45
# Palavra curta tem pouco trecho de 3 letras: só vale a busca exata.
TAMANHO_MIN_PARECIDO = 4


def _filtros(empresa, categoria_id, grupo_id, marca_id, marca, veiculo_padrao, em_estoque):
    where, params = ["empresa = %s"], [empresa]
    if categoria_id is not None:
        where.append("categoria_id = %s")
        params.append(categoria_id)
    if grupo_id is not None:
        where.append("grupo_id = %s")
        params.append(grupo_id)
    if marca_id is not None:
        where.append("marca_id = %s")
        params.append(marca_id)
    if marca:
        where.append("marca = %s")
        params.append(marca)
    if veiculo_padrao:
        where.append(f"{veiculos.TEXTO_VEICULO} ~* %s")
        params.append(veiculo_padrao)
    if em_estoque:
        where.append(f"({DISP_IMP} > 0 OR {DISP_MAR} > 0)" if empresas.tem_maraba(empresa) else f"{DISP_IMP} > 0")
    return where, params


# Ordenação escolhida na tela. Nome sem letra/número (lixo de cadastro) vai sempre para o fim.
# Preço: o da Imperatriz, ou o de Marabá se a Imperatriz não tiver; sem preço fica por último.
_PRECO = "COALESCE(preco_imperatriz, preco_maraba)"
_SEM_SIMBOLO = "regexp_replace(nome, '^[^[:alnum:]]+', '')"  # "/FILTRO AR" entra no F
ORDENS = {
    "nome_asc": f"(nome !~ '[[:alnum:]]'), {_SEM_SIMBOLO} ASC, nome, id",
    "nome_desc": f"(nome !~ '[[:alnum:]]'), {_SEM_SIMBOLO} DESC, nome, id",
    "preco_asc": f"{_PRECO} ASC NULLS LAST, nome, id",
    "preco_desc": f"{_PRECO} DESC NULLS LAST, nome, id",
    # empresas sem Marabá (AutoLeve): só o preço da Imperatriz
    "preco_asc_imp": "preco_imperatriz ASC NULLS LAST, nome, id",
    "preco_desc_imp": "preco_imperatriz DESC NULLS LAST, nome, id",
}


def _rodar(origem, where, params_where, score, params_score, pagina, por_pagina, ordem="relevancia"):
    filtro = ("WHERE " + " AND ".join(where)) if where else ""
    with conectar_sistema() as con:
        total = con.execute(f"SELECT count(*) AS n FROM {origem} {filtro}", params_where).fetchone()["n"]
        linhas = con.execute(
            f"SELECT {COLUNAS} FROM {origem} {filtro} ORDER BY {_ordem(score, ordem)} LIMIT %s OFFSET %s",
            params_where + (params_score if ordem not in ORDENS else []) + [por_pagina, (pagina - 1) * por_pagina],
        ).fetchall()
    return total, linhas


def _ordem(score, ordem):
    if ordem in ORDENS:
        return ORDENS[ordem]
    return f"{score} DESC, (nome !~ '[[:alnum:]]'), nome, id"  # relevância da busca; sem busca = A a Z


def _contar(where, params):
    filtro = ("WHERE " + " AND ".join(where)) if where else ""
    with conectar_sistema() as con:
        return con.execute(f"SELECT count(*) AS n FROM produto {filtro}", params).fetchone()["n"]


def listar(empresa, busca, categoria_id, grupo_id, marca_id, marca, veiculo_padrao, em_estoque, pagina, por_pagina, ordem="relevancia"):
    """Devolve (total, linhas, aproximada). aproximada=True quando a busca exata
    não achou nada e o resultado veio da busca por parecido."""
    if ordem.startswith("preco") and not empresas.tem_maraba(empresa):
        ordem += "_imp"
    termos = (busca or "").lower().split()
    where_f, params_f = _filtros(empresa, categoria_id, grupo_id, marca_id, marca, veiculo_padrao, em_estoque)

    # 1) Busca exata: todas as palavras aparecem em algum lugar do produto.
    where = [f"{TEXTO_BUSCA} ILIKE %s" for _ in termos] + where_f
    params = [f"%{_escapar_like(t)}%" for t in termos] + params_f
    total, linhas = _rodar("produto", where, params, "0::int", [], pagina, por_pagina, ordem)
    if total > 0 or not termos:
        return total, linhas, False

    # Se a palavra existe e só os filtros zeraram o resultado, não é erro de digitação:
    # devolve vazio em vez de mostrar "parecidos".
    if len(where_f) > 1 and _contar(where[: len(termos)] + ["empresa = %s"], params[: len(termos)] + [empresa]) > 0:
        return 0, [], False

    # 2) Nada achado: tenta palavras parecidas (ex.: "amortecedro" -> "AMORTECEDOR").
    origem = f"(SELECT *, lower({TEXTO_BUSCA}) AS txt FROM produto) p"
    where, params_w, partes, params_s = [], [], [], []
    for t in termos:
        exato = f"%{_escapar_like(t)}%"
        if len(t) < TAMANHO_MIN_PARECIDO:
            where.append("txt LIKE %s")
            params_w.append(exato)
        else:
            where.append("(txt LIKE %s OR extensions.word_similarity(%s, txt) >= %s)")
            params_w += [exato, t, LIMIAR_PARECIDO]
            partes.append("extensions.word_similarity(%s, txt)")
            params_s.append(t)
    score = "(" + " + ".join(partes) + ")" if partes else "0::int"
    total, linhas = _rodar(origem, where + where_f, params_w + params_f, score, params_s, pagina, por_pagina, ordem)
    return total, linhas, True


def buscar_por_id(empresa: str, produto_id: int):
    with conectar_sistema() as con:
        return con.execute(
            f"SELECT {COLUNAS} FROM produto WHERE id = %s AND empresa = %s", [produto_id, empresa]
        ).fetchone()


def categorias(empresa):
    with conectar_sistema() as con:
        return con.execute(
            """SELECT categoria_id AS id, categoria AS nome, count(*) AS qtd_produtos
               FROM produto WHERE empresa = %s AND categoria_id IS NOT NULL
               GROUP BY categoria_id, categoria ORDER BY categoria""",
            [empresa],
        ).fetchall()


def marcas(empresa, categoria_id=None):
    """Marcas que têm produto (na categoria escolhida, se vier). O Age tem marcas
    repetidas com o mesmo nome (ex.: AUTO NORTE), então agrupamos pelo nome."""
    filtro, params = "", [empresa]
    if categoria_id is not None:
        filtro, params = "AND categoria_id = %s", [empresa, categoria_id]
    with conectar_sistema() as con:
        return con.execute(
            f"""SELECT min(marca_id) AS id, marca AS nome, count(*) AS qtd_produtos
                FROM produto WHERE empresa = %s AND marca_id IS NOT NULL AND marca IS NOT NULL {filtro}
                GROUP BY marca ORDER BY marca""",
            params,
        ).fetchall()


def contar_veiculos(empresa, categoria_id=None):
    """Quantos produtos casam com cada montadora (na categoria escolhida, se vier)."""
    nomes, padroes = veiculos.todos()
    filtro, params = "WHERE p.empresa = %s", [nomes, padroes, empresa]
    if categoria_id is not None:
        filtro, params = "WHERE p.empresa = %s AND p.categoria_id = %s", params + [categoria_id]
    with conectar_sistema() as con:
        return con.execute(
            f"""SELECT v.nome, count(*) AS qtd_produtos
                FROM unnest(%s::text[], %s::text[]) AS v(nome, padrao)
                JOIN produto p ON lower(concat_ws(' ', p.nome, p.aplicacao, p.ref_montadora)) ~* v.padrao
                {filtro}
                GROUP BY v.nome ORDER BY v.nome""",
            params,
        ).fetchall()


def contagem_estoque(empresa):
    """(total, com estoque) do catálogo da empresa; mesma regra do filtro "Só com estoque"."""
    tem = f"({DISP_IMP} > 0 OR {DISP_MAR} > 0)" if empresas.tem_maraba(empresa) else f"{DISP_IMP} > 0"
    with conectar_sistema() as con:
        r = con.execute(
            f"SELECT COUNT(*) AS total, COUNT(*) FILTER (WHERE {tem}) AS com_estoque FROM produto WHERE empresa = %s", [empresa]
        ).fetchone()
    return r["total"], r["com_estoque"]


def ultima_sincronizacao(empresa):
    with conectar_sistema() as con:
        return con.execute(
            "SELECT terminada_em, total FROM sincronizacao WHERE empresa = %s ORDER BY id DESC LIMIT 1", [empresa]
        ).fetchone()
