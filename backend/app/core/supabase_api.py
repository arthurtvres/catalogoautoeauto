"""Chamadas ao Supabase que exigem a chave secret: cadastro de usuários (Auth) e fotos (Storage).
Nunca expor essa chave ao navegador."""
import httpx

from app.core.config import settings
from app.core.erros import Recusado

BUCKET = "produtos"
_TEMPO = 20


def _cabecalhos(extra: dict | None = None) -> dict:
    chave = settings.supabase_secret_key
    if not chave:
        raise Recusado("Esta função ainda não foi configurada no servidor (chave do Supabase).", 503)
    h = {"apikey": chave}
    if chave.startswith("eyJ"):  # chave antiga (JWT) também vai no Authorization
        h["Authorization"] = f"Bearer {chave}"
    if extra:
        h.update(extra)
    return h


def _chamar(metodo: str, caminho: str, **kwargs) -> httpx.Response:
    extra = kwargs.pop("cabecalhos", None)
    try:
        return httpx.request(
            metodo,
            f"{settings.supabase_url}{caminho}",
            headers=_cabecalhos(extra),
            timeout=_TEMPO,
            **kwargs,
        )
    except httpx.HTTPError:
        raise Recusado("Não consegui falar com o serviço de login. Tente de novo.", 502)


def _mensagem(resposta: httpx.Response) -> str:
    try:
        j = resposta.json()
        return str(j.get("msg") or j.get("message") or j.get("error_description") or "")
    except ValueError:
        return ""


# ---------- Auth ----------
def criar_usuario(email: str, senha: str, nome: str) -> str:
    """Cria o usuário já confirmado (sem e-mail de confirmação). Devolve o id."""
    r = _chamar(
        "POST", "/auth/v1/admin/users",
        json={"email": email, "password": senha, "email_confirm": True, "user_metadata": {"nome": nome}},
    )
    if r.status_code in (200, 201):
        return r.json()["id"]
    msg = _mensagem(r).lower()
    if r.status_code == 422 and ("already" in msg or "registered" in msg or "exists" in msg):
        raise Recusado("Esse e-mail já está cadastrado.", 409)
    if r.status_code == 422 and ("password" in msg or "senha" in msg):
        raise Recusado("Senha fraca demais. Use uma senha mais difícil de adivinhar.", 422)
    raise Recusado("Não consegui cadastrar o usuário. Tente de novo.", 502)


def apagar_usuario(user_id: str) -> None:
    _chamar("DELETE", f"/auth/v1/admin/users/{user_id}")


def definir_banido(user_id: str, banido: bool) -> None:
    """Bloqueia (ou libera) o login do usuário no Supabase."""
    r = _chamar("PUT", f"/auth/v1/admin/users/{user_id}", json={"ban_duration": "876000h" if banido else "none"})
    if r.status_code != 200:
        raise Recusado("Não consegui alterar o acesso no serviço de login. Tente de novo.", 502)


def trocar_senha(user_id: str, senha: str) -> None:
    r = _chamar("PUT", f"/auth/v1/admin/users/{user_id}", json={"password": senha})
    if r.status_code == 200:
        return
    if r.status_code == 422:
        raise Recusado("Senha fraca demais. Use uma senha mais difícil de adivinhar.", 422)
    raise Recusado("Não consegui trocar a senha. Tente de novo.", 502)


# ---------- Storage (fotos) ----------
def url_publica(caminho: str) -> str:
    return f"{settings.supabase_url}/storage/v1/object/public/{BUCKET}/{caminho}"


def enviar_foto(caminho: str, jpeg: bytes) -> str:
    r = _chamar(
        "POST", f"/storage/v1/object/{BUCKET}/{caminho}",
        content=jpeg,
        cabecalhos={"Content-Type": "image/jpeg", "Cache-Control": "max-age=31536000"},
    )
    if r.status_code not in (200, 201):
        raise Recusado("Não consegui guardar a foto. Tente de novo.", 502)
    return url_publica(caminho)


def apagar_foto(caminho: str) -> None:
    """Melhor esforço: se falhar, só sobra um arquivo órfão."""
    try:
        _chamar("DELETE", f"/storage/v1/object/{BUCKET}/{caminho}")
    except Recusado:
        pass
