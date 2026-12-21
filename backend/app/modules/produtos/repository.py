"""Banco do catálogo (Supabase). SQL só aqui."""
from app.core.banco_sistema import conectar_sistema
from app.modules.produtos.age import COLUNAS

ESQUEMA = """
CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA extensions;

CREATE TABLE IF NOT EXISTS produto (
    id                    INTEGER PRIMARY KEY,
    cod_interno           TEXT NOT NULL,
    cod_produto           TEXT NOT NULL,
    nome                  TEXT NOT NULL,
    aplicacao             TEXT,
    ref_montadora         TEXT,
    codigo_barras         TEXT,
    marca_id              INTEGER,
    marca                 TEXT,
    categoria_id          INTEGER,
    categoria             TEXT,
    grupo_id              INTEGER,
    grupo                 TEXT,
    unidade               TEXT,
    qtd_embalagem         NUMERIC(12,4),
    preco_imperatriz      NUMERIC(12,2),
    preco_maraba          NUMERIC(12,2),
    estoque_imperatriz    NUMERIC(14,3) NOT NULL DEFAULT 0,
    reservado_imperatriz  NUMERIC(14,3) NOT NULL DEFAULT 0,
    estoque_maraba        NUMERIC(14,3) NOT NULL DEFAULT 0,
    reservado_maraba      NUMERIC(14,3) NOT NULL DEFAULT 0,
    atualizado_em         TIMESTAMP NOT NULL DEFAULT timezone('America/Sao_Paulo', now())
);
CREATE INDEX IF NOT EXISTS produto_cod_produto_idx ON produto (cod_produto);
CREATE INDEX IF NOT EXISTS produto_cod_interno_idx ON produto (cod_interno);
CREATE INDEX IF NOT EXISTS produto_categoria_idx   ON produto (categoria_id);
CREATE INDEX IF NOT EXISTS produto_marca_idx       ON produto (marca_id);
CREATE INDEX IF NOT EXISTS produto_nome_trgm       ON produto USING gin (nome extensions.gin_trgm_ops);
ALTER TABLE produto ENABLE ROW LEVEL SECURITY;

-- Várias empresas no mesmo catálogo: o código do Age se repete entre elas.
ALTER TABLE produto ADD COLUMN IF NOT EXISTS empresa TEXT NOT NULL DEFAULT 'autoeauto';
DO $$ BEGIN
  IF (SELECT array_length(conkey, 1) FROM pg_constraint
      WHERE conrelid = 'produto'::regclass AND contype = 'p') = 1 THEN
    ALTER TABLE produto DROP CONSTRAINT produto_pkey;
    ALTER TABLE produto ADD PRIMARY KEY (empresa, id);
  END IF;
END $$;

CREATE TABLE IF NOT EXISTS sincronizacao (
    id            SERIAL PRIMARY KEY,
    iniciada_em   TIMESTAMP NOT NULL,
    terminada_em  TIMESTAMP NOT NULL,
    total         INTEGER NOT NULL,
    removidos     INTEGER NOT NULL
);
ALTER TABLE sincronizacao ADD COLUMN IF NOT EXISTS empresa TEXT NOT NULL DEFAULT 'autoeauto';
ALTER TABLE sincronizacao ENABLE ROW LEVEL SECURITY;

-- Edição feita no catálogo (comprador). A sincronização diária não pode desfazer.
ALTER TABLE produto ADD COLUMN IF NOT EXISTS edicoes     TEXT[] NOT NULL DEFAULT '{}';
ALTER TABLE produto ADD COLUMN IF NOT EXISTS foto_url    TEXT;
ALTER TABLE produto ADD COLUMN IF NOT EXISTS editado_por UUID;
ALTER TABLE produto ADD COLUMN IF NOT EXISTS editado_em  TIMESTAMP;

-- Última compra (vem do Age; só comprador e admin enxergam)
ALTER TABLE produto ADD COLUMN IF NOT EXISTS ultima_compra_data  DATE;
ALTER TABLE produto ADD COLUMN IF NOT EXISTS ultima_compra_valor NUMERIC(14,4);

-- Brinde (flag do Age): fica fora dos relatórios e alertas de produto
ALTER TABLE produto ADD COLUMN IF NOT EXISTS brinde BOOLEAN NOT NULL DEFAULT FALSE;

INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES ('produtos', 'produtos', TRUE, 5242880, ARRAY['image/jpeg'])
ON CONFLICT (id) DO NOTHING;
"""

# Campos que o comprador pode editar. Se foi editado, o Age não sobrescreve mais.
EDITAVEIS = ("nome", "aplicacao", "marca", "ref_montadora")

_TODAS = ["empresa"] + COLUNAS
_CAMPOS = ", ".join(_TODAS)
_VALORES = ", ".join(f"%({c})s" for c in _TODAS)


def _atualiza(c: str) -> str:
    if c in EDITAVEIS:
        return f"{c} = CASE WHEN '{c}' = ANY(produto.edicoes) THEN produto.{c} ELSE EXCLUDED.{c} END"
    return f"{c} = EXCLUDED.{c}"


_ATUALIZA = ", ".join(_atualiza(c) for c in COLUNAS if c != "id")
UPSERT = (
    f"INSERT INTO produto ({_CAMPOS}) VALUES ({_VALORES}) "
    f"ON CONFLICT (empresa, id) DO UPDATE SET {_ATUALIZA}, "
    f"atualizado_em = timezone('America/Sao_Paulo', now())"
)


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def gravar_produtos(empresa, produtos):
    """Atualiza/insere todos e apaga os que saíram do AGE (só dessa empresa).
    Tudo numa transação. Devolve quantos foram removidos."""
    ids = [p["id"] for p in produtos]
    with conectar_sistema() as con:
        with con.cursor() as cur:
            cur.executemany(UPSERT, produtos)
            cur.execute("DELETE FROM produto WHERE empresa = %s AND id <> ALL(%s)", (empresa, ids))
            return cur.rowcount


def registrar_sincronizacao(empresa, iniciada_em, terminada_em, total, removidos):
    with conectar_sistema() as con:
        con.execute(
            "INSERT INTO sincronizacao (empresa, iniciada_em, terminada_em, total, removidos) "
            "VALUES (%s, %s, %s, %s, %s)",
            (empresa, iniciada_em, terminada_em, total, removidos),
        )


def atualizar_produto(empresa: str, produto_id: int, campos: dict, usuario_id: str) -> bool:
    """Grava os campos editados e marca que vieram de edição (a sincronização respeita).
    campos: só chaves de EDITAVEIS. Devolve False se o produto não existe."""
    assert campos and set(campos) <= set(EDITAVEIS)
    sets = ", ".join(f"{c} = %({c})s" for c in campos)
    params = {
        **campos,
        "_editados": list(campos),
        "_por": usuario_id,
        "_id": produto_id,
        "_emp": empresa,
    }
    with conectar_sistema() as con:
        cur = con.execute(
            f"""UPDATE produto SET {sets},
                    edicoes = ARRAY(SELECT DISTINCT unnest(edicoes || %(_editados)s::text[])),
                    editado_por = %(_por)s::uuid,
                    editado_em = timezone('America/Sao_Paulo', now())
                WHERE id = %(_id)s AND empresa = %(_emp)s""",
            params,
        )
        return cur.rowcount > 0


def foto_atual(empresa: str, produto_id: int):
    """(cod_produto, foto_url) ou None se o produto não existe."""
    with conectar_sistema() as con:
        linha = con.execute(
            "SELECT cod_produto, foto_url FROM produto WHERE id = %s AND empresa = %s", [produto_id, empresa]
        ).fetchone()
    return linha


def definir_foto(empresa: str, produto_id: int, foto_url: str | None, usuario_id: str) -> bool:
    with conectar_sistema() as con:
        cur = con.execute(
            """UPDATE produto SET foto_url = %s, editado_por = %s::uuid,
                      editado_em = timezone('America/Sao_Paulo', now())
               WHERE id = %s AND empresa = %s""",
            [foto_url, usuario_id, produto_id, empresa],
        )
        return cur.rowcount > 0
