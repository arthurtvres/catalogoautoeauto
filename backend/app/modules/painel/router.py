"""Painel inicial (resumo). Quem vê o quê vem das permissões de cada relatório."""
from fastapi import APIRouter, Depends

from app.modules.painel import service
from app.modules.usuarios.acesso import empresa_atual, perfil_logado

router = APIRouter(prefix="/painel")


@router.get("")
def painel(empresa: str = Depends(empresa_atual), perfil: dict = Depends(perfil_logado)):
    return service.resumo(empresa, perfil)
