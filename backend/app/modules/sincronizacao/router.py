"""Botão "Atualizar agora": qualquer usuário ativo pode pedir (e ver como está)."""
from fastapi import APIRouter, Depends

from app.modules.sincronizacao import service
from app.modules.sincronizacao.schemas import Estado
from app.modules.usuarios.acesso import empresa_atual, perfil_logado

router = APIRouter()


@router.get("/sincronizacao", response_model=Estado)
def estado(_perfil: dict = Depends(perfil_logado), empresa: str = Depends(empresa_atual)):
    return service.estado(empresa)


@router.post("/sincronizacao", response_model=Estado, status_code=202)
def pedir(perfil: dict = Depends(perfil_logado), empresa: str = Depends(empresa_atual)):
    return service.pedir(perfil, empresa)
