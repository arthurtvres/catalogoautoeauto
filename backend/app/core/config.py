"""Configurações lidas do .env. Campo novo aqui -> também no .env.example."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Banco do AGE (só leitura). Só o job de sincronização usa; a API na Vercel não precisa.
    db_host: str = ""
    db_port: int = 5432
    db_name: str = ""
    db_user: str = ""
    db_password: str = ""

    # Banco do AGE da AutoLeve (outro servidor). Vazio = AutoLeve ainda não configurada nesta máquina.
    leve_db_host: str = ""
    leve_db_port: int = 5432
    leve_db_name: str = ""
    leve_db_user: str = ""
    leve_db_password: str = ""
    # Fotos da AutoLeve (vazio = sem foto por enquanto)
    leve_fotos_base_url: str = ""

    # "producao" desliga as páginas /docs e /openapi.json da API
    ambiente: str = "desenvolvimento"

    # Banco do catálogo (Supabase)
    supabase_db_url: str = ""

    # Login (Supabase Auth). A URL do projeto não é segredo.
    supabase_url: str = "https://tjbegtgvhnbfjpeqftqx.supabase.co"

    # Chave "secret" do Supabase (Settings > API Keys). É SEGREDO: só no .env e na Vercel.
    # Serve para cadastrar usuários e guardar fotos. Sem ela o resto da API funciona.
    supabase_secret_key: str = ""

    # Foto = fotos_base_url + "/" + código do produto + ".JPG"
    fotos_base_url: str = ""

    # Quem pode chamar a API pelo navegador
    cors_origens: list[str] = [
        "https://catalogo.autoeauto.com.br",
        "http://localhost:5173",
    ]


settings = Settings()
