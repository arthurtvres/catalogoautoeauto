"""Alertas: lista completa (tela Alertas) e só o total (número no menu e no painel)."""
from fastapi import APIRouter, Depends, Query

from app.modules.alertas import service
from app.modules.usuarios.acesso import empresa_atual, perfil_logado

router = APIRouter(prefix="/alertas")


@router.get("")
def alertas(limite: int = Query(50, ge=1, le=500), empresa: str = Depends(empresa_atual), perfil: dict = Depends(perfil_logado)):
    return service.resumo(empresa, perfil, limite)


@router.get("/total")
def total(empresa: str = Depends(empresa_atual), perfil: dict = Depends(perfil_logado)):
    return {"total": service.resumo(empresa, perfil, 1)["total"]}
