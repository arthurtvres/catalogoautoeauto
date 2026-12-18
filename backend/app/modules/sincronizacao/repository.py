"""Pedidos de atualização feitos pelo botão do site. SQL só aqui.
A API (Vercel) não enxerga o Age: ela só grava o pedido; quem sincroniza é a máquina
da empresa (scripts/atender_pedidos.py), que olha esta tabela a cada minuto."""
from app.core.banco_sistema import conectar_sistema

ESQUEMA = """
CREATE TABLE IF NOT EXISTS sincronizacao_pedido (
    id            SERIAL PRIMARY KEY,
    pedido_em     TIMESTAMP NOT NULL DEFAULT timezone('America/Sao_Paulo', now()),
    pedido_por    UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    pedido_nome   TEXT,
    status        TEXT NOT NULL DEFAULT 'pendente' CHECK (status IN ('pendente', 'rodando', 'ok', 'erro')),
    iniciada_em   TIMESTAMP,
    terminada_em  TIMESTAMP,
    mensagem      TEXT,
    total         INTEGER
);
ALTER TABLE sincronizacao_pedido ADD COLUMN IF NOT EXISTS empresa TEXT NOT NULL DEFAULT 'autoeauto';
-- no máximo um pedido em andamento por empresa (o banco garante, mesmo com 2 cliques juntos)
DROP INDEX IF EXISTS sincronizacao_pedido_um_ativo;
CREATE UNIQUE INDEX IF NOT EXISTS sincronizacao_pedido_um_ativo_empresa
    ON sincronizacao_pedido (empresa) WHERE status IN ('pendente', 'rodando');
ALTER TABLE sincronizacao_pedido ENABLE ROW LEVEL SECURITY;
"""

_AGORA = "timezone('America/Sao_Paulo', now())"


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def expirar_travados():
    """Pedido que ninguém atendeu (máquina desligada) ou que travou não pode bloquear o botão."""
    with conectar_sistema() as con:
        con.execute(
            f"""UPDATE sincronizacao_pedido SET status = 'erro', terminada_em = {_AGORA},
                       mensagem = 'O computador que atualiza não respondeu. Tente de novo mais tarde.'
                WHERE status = 'pendente' AND pedido_em < {_AGORA} - interval '10 minutes'"""
        )
        con.execute(
            f"""UPDATE sincronizacao_pedido SET status = 'erro', terminada_em = {_AGORA},
                       mensagem = 'A atualização demorou demais e foi cancelada.'
                WHERE status = 'rodando' AND iniciada_em < {_AGORA} - interval '30 minutes'"""
        )


def ultimo(empresa):
    """Último pedido da empresa + quantos segundos desde que terminou (None se não terminou)."""
    with conectar_sistema() as con:
        return con.execute(
            f"""SELECT status, pedido_nome, mensagem, total, terminada_em,
                       EXTRACT(EPOCH FROM ({_AGORA} - terminada_em))::int AS segundos_desde_fim
                FROM sincronizacao_pedido WHERE empresa = %s ORDER BY id DESC LIMIT 1""",
            [empresa],
        ).fetchone()


def criar(empresa: str, user_id: str, nome: str) -> bool:
    """False se já existe um pedido em andamento."""
    with conectar_sistema() as con:
        cur = con.execute(
            """INSERT INTO sincronizacao_pedido (empresa, pedido_por, pedido_nome) VALUES (%s, %s::uuid, %s)
               ON CONFLICT DO NOTHING""",
            [empresa, user_id, nome],
        )
        return cur.rowcount > 0


def reivindicar():
    """Para a máquina da empresa: pega o pedido pendente (e marca 'rodando'). None se não há."""
    with conectar_sistema() as con:
        return con.execute(
            f"""UPDATE sincronizacao_pedido SET status = 'rodando', iniciada_em = {_AGORA}
                WHERE id = (SELECT id FROM sincronizacao_pedido WHERE status = 'pendente'
                            ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
                RETURNING id, empresa"""
        ).fetchone()


def concluir(pedido_id: int, ok: bool, mensagem: str, total: int | None = None):
    with conectar_sistema() as con:
        con.execute(
            f"""UPDATE sincronizacao_pedido SET status = %s, terminada_em = {_AGORA},
                       mensagem = %s, total = %s WHERE id = %s""",
            ["ok" if ok else "erro", mensagem, total, pedido_id],
        )
