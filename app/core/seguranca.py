"""Login: confere o token (JWT) que o Supabase Auth entregou ao front."""
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.core.config import settings

_bearer = HTTPBearer(auto_error=False)
_emissor = f"{settings.supabase_url}/auth/v1"
# Chaves públicas do Supabase; o cliente guarda em cache.
_jwks = PyJWKClient(f"{_emissor}/.well-known/jwks.json")


def usuario_logado(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict:
    """Dependência: 401 se não tiver token válido. Devolve os dados do token."""
    if cred is None:
        raise HTTPException(status_code=401, detail="Faça login.")
    try:
        chave = _jwks.get_signing_key_from_jwt(cred.credentials)
        return jwt.decode(
            cred.credentials,
            chave.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=_emissor,
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Login inválido ou expirado.")
