"""Configurações lidas do .env. Campo novo aqui -> também no .env.example."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Banco do AGE (só leitura)
    db_host: str
    db_port: int = 5432
    db_name: str
    db_user: str
    db_password: str

    # Banco do catálogo (Supabase)
    supabase_db_url: str = ""

    # Login (Supabase Auth). A URL do projeto não é segredo.
    supabase_url: str = "https://tjbegtgvhnbfjpeqftqx.supabase.co"

    # Foto = fotos_base_url + "/" + código do produto + ".JPG"
    fotos_base_url: str = ""

    # Quem pode chamar a API pelo navegador
    cors_origens: list[str] = [
        "https://catalogo.autoeauto.com.br",
        "http://localhost:5173",
    ]


settings = Settings()
