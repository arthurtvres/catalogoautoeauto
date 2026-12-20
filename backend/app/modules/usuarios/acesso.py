"""Quem pode o quê. Toda rota (menos /saude) usa uma destas dependências.

O que cada um VÊ (relatórios, lucro, custo, edição) vem das permissões (usuarios/permissoes.py), que o
admin personaliza por usuário. Cadastrar gente segue a função (service de usuários).

Papéis:
  admin    tudo (o Arthur)
  geral    acesso geral (o dono): todas as empresas; cadastra comprador e vendedor
  comprador  cadastra vendedores, edita produtos e fotos
  vendedor só consulta
"""
import time

from fastapi import Depends, Header, HTTPException

from app.core import empresas

from app.core.seguranca import usuario_logado
from app.modules.usuarios import permissoes, repository

# O papel/ativo fica um instante em memória para não ir ao banco a cada clique.
# Desativar alguém vale em até _VALIDADE segundos (na hora, na instância que fez a troca).
_VALIDADE = 20
_cache: dict[str, tuple[float, dict | None]] = {}


def esquecer(user_id: str) -> None:
    _cache.pop(user_id, None)


def perfil_logado(token: dict = Depends(usuario_logado)) -> dict:
    """Login válido E cadastrado como usuário ativo. Devolve {id, nome, email, papel, ativo, ...}."""
    uid = token.get("sub")
    if not uid:
        raise HTTPException(status_code=401, detail="Login inválido ou expirado.")
    agora = time.monotonic()
    guardado = _cache.get(uid)
    if guardado and guardado[0] > agora:
        perfil = guardado[1]
    else:
        perfil = repository.buscar(uid)
        if perfil:
            perfil = {**perfil, "permissoes": permissoes.efetivas(perfil["papel"], perfil.get("permissoes"))}
        if perfil and perfil["papel"] in ("admin", "geral"):
            perfil = {**perfil, "empresas": empresas.TODAS}  # admin e acesso geral veem todas
        _cache[uid] = (agora + _VALIDADE, perfil)
    if not perfil or not perfil["ativo"]:
        raise HTTPException(status_code=403, detail="Seu acesso não está liberado. Fale com o responsável pelo catálogo.")
    return perfil


def exige(*papeis: str):
    def dependencia(perfil: dict = Depends(perfil_logado)) -> dict:
        if perfil["papel"] not in papeis:
            raise HTTPException(status_code=403, detail="Você não tem permissão para isso.")
        return perfil

    return dependencia


so_admin = exige("admin")


def exige_permissao(*chaves: str):
    """Libera quem tem TODAS as permissões pedidas (padrão da função ou personalizada pelo admin)."""
    def dependencia(perfil: dict = Depends(perfil_logado)) -> dict:
        if not set(chaves) <= set(perfil.get("permissoes") or []):
            raise HTTPException(status_code=403, detail="Você não tem permissão para isso.")
        return perfil

    return dependencia


def tem(perfil: dict | None, chave: str) -> bool:
    return bool(perfil) and chave in (perfil.get("permissoes") or [])

gere_usuarios = exige("admin", "geral", "comprador")  # tela Usuários (o service limita quem cria quem)


def empresa_atual(x_empresa: str | None = Header(None), perfil: dict = Depends(perfil_logado)) -> str:
    """Empresa que o usuário está vendo (cabeçalho X-Empresa; sem ele = Auto e Auto).
    Só vale se o perfil tem acesso a ela."""
    escolhida = (x_empresa or empresas.PADRAO).strip().lower()
    if not empresas.valida(escolhida):
        raise HTTPException(status_code=400, detail="Empresa desconhecida.")
    if escolhida not in (perfil.get("empresas") or [empresas.PADRAO]):
        raise HTTPException(status_code=403, detail="Você não tem acesso a essa empresa.")
    return escolhida
