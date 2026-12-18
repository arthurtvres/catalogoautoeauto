"""Conexão com o banco do catálogo (Supabase). Aqui a gente grava."""
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import settings

_pool = None


def _pegar_pool():
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            settings.supabase_db_url,
            min_size=1,
            max_size=3,  # na Vercel cada instância tem o seu pool: poucas conexões cada
            # prepare_threshold=None: o pooler do Supabase não aceita prepared statements
            kwargs={"row_factory": dict_row, "prepare_threshold": None},
        )
    return _pool


@contextmanager
def conectar_sistema():
    """Commit ao sair do with; rollback se der erro."""
    with _pegar_pool().connection() as con:
        yield con


def fechar():
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
