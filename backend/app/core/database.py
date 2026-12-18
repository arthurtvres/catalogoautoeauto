"""Conexão com o banco do AGE. SOMENTE LEITURA: nada nosso é gravado aqui."""
import psycopg
from psycopg.rows import dict_row

from app.core import empresas


def conectar(empresa: str = empresas.PADRAO):
    return psycopg.connect(
        **empresas.params_age(empresa),
        row_factory=dict_row,
        options="-c default_transaction_read_only=on -c search_path=dados,wv,public",
    )
