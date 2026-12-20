"""Perfis dos usuários (tabela perfil no Supabase). SQL só aqui.
O login em si (e-mail e senha) fica no Supabase Auth; aqui só o papel de cada um."""
from app.core.banco_sistema import conectar_sistema

ESQUEMA = """
CREATE TABLE IF NOT EXISTS perfil (
    user_id    UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    nome       TEXT NOT NULL,
    email      TEXT NOT NULL,
    papel      TEXT NOT NULL,
    ativo      BOOLEAN NOT NULL DEFAULT TRUE,
    criado_por UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    criado_em  TIMESTAMP NOT NULL DEFAULT timezone('America/Sao_Paulo', now())
);
CREATE UNIQUE INDEX IF NOT EXISTS perfil_email_idx ON perfil (lower(email));
ALTER TABLE perfil ADD COLUMN IF NOT EXISTS empresas TEXT[] NOT NULL DEFAULT '{autoeauto}';
ALTER TABLE perfil DROP CONSTRAINT IF EXISTS perfil_papel_check;
ALTER TABLE perfil ADD CONSTRAINT perfil_papel_check CHECK (papel IN ('admin', 'comprador', 'vendedor', 'geral'));
ALTER TABLE perfil ADD COLUMN IF NOT EXISTS permissoes TEXT[];  -- NULL = padrão da função
ALTER TABLE perfil ENABLE ROW LEVEL SECURITY;
"""

_CAMPOS = "user_id::text AS id, nome, email, papel, ativo, criado_em, empresas, permissoes"


def criar_tabelas():
    with conectar_sistema() as con:
        con.execute(ESQUEMA)


def buscar(user_id: str):
    with conectar_sistema() as con:
        return con.execute(
            f"SELECT {_CAMPOS} FROM perfil WHERE user_id = %s::uuid", [user_id]
        ).fetchone()


def listar(papeis: list[str]):
    with conectar_sistema() as con:
        return con.execute(
            f"SELECT {_CAMPOS} FROM perfil WHERE papel = ANY(%s) ORDER BY ativo DESC, lower(nome)",
            [papeis],
        ).fetchall()


def inserir(user_id: str, nome: str, email: str, papel: str, criado_por: str, empresas: list[str]):
    with conectar_sistema() as con:
        return con.execute(
            f"""INSERT INTO perfil (user_id, nome, email, papel, criado_por, empresas)
                VALUES (%s::uuid, %s, %s, %s, %s::uuid, %s) RETURNING {_CAMPOS}""",
            [user_id, nome, email, papel, criado_por, empresas],
        ).fetchone()


def atualizar(user_id: str, nome=None, ativo=None, papel=None, empresas=None):
    """Muda só o que veio (None = não mexe)."""
    with conectar_sistema() as con:
        return con.execute(
            f"""UPDATE perfil SET nome  = COALESCE(%s, nome),
                                  ativo = COALESCE(%s, ativo),
                                  papel = COALESCE(%s, papel),
                                  empresas = COALESCE(%s, empresas)
                WHERE user_id = %s::uuid RETURNING {_CAMPOS}""",
            [nome, ativo, papel, empresas, user_id],
        ).fetchone()


def definir_permissoes(user_id: str, permissoes):
    """permissoes: lista (personalizada) ou None (volta ao padrão da função)."""
    with conectar_sistema() as con:
        return con.execute(
            f"UPDATE perfil SET permissoes = %s WHERE user_id = %s::uuid RETURNING {_CAMPOS}",
            [permissoes, user_id],
        ).fetchone()
