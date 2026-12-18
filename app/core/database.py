"""Conexão com o banco do AGE. SOMENTE LEITURA: nada nosso é gravado aqui."""
import psycopg
from psycopg.rows import dict_row

from app.core.config import settings


def conectar():
    return psycopg.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
        row_factory=dict_row,
        options="-c default_transaction_read_only=on -c search_path=dados,wv,public",
    )
