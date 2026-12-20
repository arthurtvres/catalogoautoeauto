"""Relatórios. Cada um exige a permissão dele; faturamento, lucro e totais têm permissões próprias (o admin personaliza)."""
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query

from app.modules.relatorios import service, vendedores_service
from app.modules.relatorios.schemas import Meses, Ranking, RankingVendedores
from app.modules.usuarios.acesso import empresa_atual, exige_permissao

router = APIRouter(prefix="/relatorios")


@router.get("/meses", response_model=Meses)
def meses(empresa: str = Depends(empresa_atual), _: dict = Depends(exige_permissao("relatorio_produtos"))):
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
    perfil: dict = Depends(exige_permissao("relatorio_produtos")),
):
    return service.ranking(empresa, mes, busca, pagina, por_pagina, perfil, ordem, crescente)


@router.get("/vendedores/meses", response_model=Meses)
def vendedores_meses(empresa: str = Depends(empresa_atual), _: dict = Depends(exige_permissao("relatorio_vendedores"))):
    return vendedores_service.meses(empresa)


@router.get("/vendedores/ranking", response_model=RankingVendedores)
def vendedores_ranking(
    mes: date | None = Query(None, description="Qualquer dia do mês (sem: o mês mais recente)"),
    ordem: Literal["valor", "lucro", "pedidos", "variacao"] = "valor",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_vendedores")),
):
    return vendedores_service.ranking(empresa, mes, perfil, ordem, crescente)
