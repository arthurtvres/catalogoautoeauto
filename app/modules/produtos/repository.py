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

CREATE TABLE IF NOT EXISTS sincronizacao (
    id            SERIAL PRIMARY KEY,
    iniciada_em   TIMESTAMP NOT NULL,
    terminada_em  TIMESTAMP NOT NULL,
    total         INTEGER NOT NULL,
    removidos     INTEGER NOT NULL
);
ALTER TABLE sincronizacao ENABLE ROW LEVEL SECURITY;
"""

_CAMPOS = ", ".join(COLUNAS)
_VALORES = ", ".join(f"%({c})s" for c in COLUNAS)
_ATUALIZA = ", ".join(f"{c} = EXCLUDED.{c}" for c in COLUNAS if c != "id")
UPSERT = (
    f"INSERT INTO produto ({_CAMPOS}) VALUES ({_VALORES}) "
    f"ON CONFLICT (id) DO UPDATE SET {_ATUALIZA}, "
    f"atualizado_em = timezone('America/Sao_Paulo', now())"
)


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def gravar_produtos(produtos):
    """Atualiza/insere todos e apaga os que saíram do AGE. Tudo numa transação.
    Devolve quantos foram removidos."""
    ids = [p["id"] for p in produtos]
    with conectar_sistema() as con:
        with con.cursor() as cur:
            cur.executemany(UPSERT, produtos)
            cur.execute("DELETE FROM produto WHERE id <> ALL(%s)", (ids,))
            return cur.rowcount


def registrar_sincronizacao(iniciada_em, terminada_em, total, removidos):
    with conectar_sistema() as con:
        con.execute(
            "INSERT INTO sincronizacao (iniciada_em, terminada_em, total, removidos) "
            "VALUES (%s, %s, %s, %s)",
            (iniciada_em, terminada_em, total, removidos),
        )
