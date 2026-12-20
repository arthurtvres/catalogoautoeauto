"""Relatórios: comprador, acesso geral e admin. Os totais de faturamento e lucro: só acesso geral e admin."""
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query

from app.modules.relatorios import service
from app.modules.relatorios.schemas import Meses, Ranking
from app.modules.usuarios.acesso import empresa_atual, perfil_logado, ve_gestao

router = APIRouter(prefix="/relatorios", dependencies=[Depends(ve_gestao)])


@router.get("/meses", response_model=Meses)
def meses(empresa: str = Depends(empresa_atual)):
    return service.meses(empresa)


@router.get("/ranking", response_model=Ranking)
def ranking(
    mes: date | None = Query(None, description="Qualquer dia do mês (sem: o mês mais recente)"),
    busca: str = "",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(50, ge=1, le=200),
    ordem: Literal["quantidade", "valor", "lucro", "variacao"] = "quantidade",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(perfil_logado),
):
    return service.ranking(empresa, mes, busca, pagina, por_pagina, perfil, ordem, crescente)
