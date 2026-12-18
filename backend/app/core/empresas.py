"""As empresas do catálogo. Cada uma tem o seu Age; os dados ficam no mesmo Supabase,
separados pela coluna `empresa`. Para somar uma empresa: uma linha aqui + variáveis no config."""
from app.core.config import settings

PADRAO = "autoeauto"
NOMES = {"autoeauto": "Auto e Auto", "autoleve": "AutoLeve"}
TODAS = list(NOMES)


# Lojas de cada empresa (o padrão é as duas). A AutoLeve só tem Imperatriz.
LOJAS = {"autoleve": ("imperatriz",)}


def tem_maraba(empresa: str) -> bool:
    return "maraba" in LOJAS.get(empresa, ("imperatriz", "maraba"))


def valida(empresa: str) -> bool:
    return empresa in NOMES


def params_age(empresa: str) -> dict:
    """Dados de conexão com o Age da empresa."""
    if empresa == "autoleve":
        s = settings
        return dict(host=s.leve_db_host, port=s.leve_db_port, dbname=s.leve_db_name,
                    user=s.leve_db_user, password=s.leve_db_password)
    s = settings
    return dict(host=s.db_host, port=s.db_port, dbname=s.db_name, user=s.db_user, password=s.db_password)


def faltando(empresa: str) -> list[str]:
    """Nomes das variáveis do .env que estão vazias para essa empresa."""
    prefixo = "LEVE_DB_" if empresa == "autoleve" else "DB_"
    p = params_age(empresa)
    return [prefixo + nome for nome, chave in (("HOST", "host"), ("NAME", "dbname"), ("USER", "user")) if not p[chave]]


def configurada(empresa: str) -> bool:
    """Esta máquina sabe conectar no Age dessa empresa?"""
    p = params_age(empresa)
    return bool(p["host"] and p["dbname"] and p["user"])


def fotos_base_url(empresa: str) -> str:
    return settings.leve_fotos_base_url if empresa == "autoleve" else settings.fotos_base_url


def indice(empresa: str) -> int:
    return TODAS.index(empresa)
