"""Relatórios. Cada um exige a permissão dele; faturamento, lucro e totais têm permissões próprias (o admin personaliza)."""
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.relatorios import clientes_service, estoque_service, exportacao, service, vendedores_service
from app.modules.relatorios.schemas import ClientesParados, EstoqueParado, Meses, Ranking, RankingVendedores, Ruptura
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
    ordem: Literal["quantidade", "valor", "lucro", "margem", "variacao"] = "quantidade",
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


def _baixar(arquivo: tuple[bytes, str, str]) -> Response:
    dados, media, nome = arquivo
    return Response(dados, media_type=media, headers={"Content-Disposition": f'attachment; filename="{nome}"'})


@router.get("/ranking/exportar")
def ranking_exportar(
    formato: Literal["xlsx", "pdf"] = "xlsx",
    mes: date | None = None,
    busca: str = "",
    ordem: Literal["quantidade", "valor", "lucro", "margem", "variacao"] = "quantidade",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_produtos")),
):
    return _baixar(exportacao.produtos(empresa, mes, busca, ordem, crescente, perfil, formato))


@router.get("/vendedores/ranking/exportar")
def vendedores_exportar(
    formato: Literal["xlsx", "pdf"] = "xlsx",
    mes: date | None = None,
    ordem: Literal["valor", "lucro", "pedidos", "variacao"] = "valor",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_vendedores")),
):
    return _baixar(exportacao.vendedores(empresa, mes, ordem, crescente, perfil, formato))


# ─── Estoque parado ───
@router.get("/estoque-parado", response_model=EstoqueParado)
def estoque_parado(
    janela: int = Query(6, description="Meses sem nenhuma venda: 3, 6 ou 12"),
    busca: str = "",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(50, ge=1, le=200),
    ordem: Literal["valor", "estoque", "ultima_venda", "nome"] = "valor",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_estoque_parado")),
):
    return estoque_service.parados(empresa, janela, busca, pagina, por_pagina, perfil, ordem, crescente)


@router.get("/estoque-parado/exportar")
def estoque_parado_exportar(
    formato: Literal["xlsx", "pdf"] = "xlsx",
    janela: int = 6,
    busca: str = "",
    ordem: Literal["valor", "estoque", "ultima_venda", "nome"] = "valor",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_estoque_parado")),
):
    return _baixar(exportacao.parados(empresa, janela, busca, ordem, crescente, perfil, formato))


# ─── Ruptura ───
@router.get("/ruptura", response_model=Ruptura)
def ruptura(
    dias: int = Query(15, description="Estoque que dura até quantos dias conta como baixo: 7, 15 ou 30"),
    situacao: Literal["todos", "zerado", "baixo"] = "todos",
    busca: str = "",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(50, ge=1, le=200),
    ordem: Literal["giro", "venda", "cobertura", "nome"] = "giro",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_ruptura")),
):
    return estoque_service.ruptura(empresa, dias, situacao, busca, pagina, por_pagina, perfil, ordem, crescente)


@router.get("/ruptura/exportar")
def ruptura_exportar(
    formato: Literal["xlsx", "pdf"] = "xlsx",
    dias: int = 15,
    situacao: Literal["todos", "zerado", "baixo"] = "todos",
    busca: str = "",
    ordem: Literal["giro", "venda", "cobertura", "nome"] = "giro",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_ruptura")),
):
    return _baixar(exportacao.ruptura(empresa, dias, situacao, busca, ordem, crescente, perfil, formato))


# ─── Clientes que pararam de comprar ───
@router.get("/clientes", response_model=ClientesParados)
def clientes(
    dias: int = Query(60, description="Dias sem comprar: 30, 60 ou 90"),
    pedidos_min: int = Query(2, description="Mínimo de pedidos no período: 1, 2, 3 ou 5"),
    busca: str = "",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(50, ge=1, le=200),
    ordem: Literal["valor", "pedidos", "dias", "nome"] = "dias",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_clientes")),
):
    return clientes_service.parados(empresa, dias, pedidos_min, busca, pagina, por_pagina, perfil, ordem, crescente)


@router.get("/clientes/exportar")
def clientes_exportar(
    formato: Literal["xlsx", "pdf"] = "xlsx",
    dias: int = 60,
    pedidos_min: int = 2,
    busca: str = "",
    ordem: Literal["valor", "pedidos", "dias", "nome"] = "dias",
    crescente: bool = False,
    empresa: str = Depends(empresa_atual),
    perfil: dict = Depends(exige_permissao("relatorio_clientes")),
):
    return _baixar(exportacao.clientes(empresa, dias, pedidos_min, busca, ordem, crescente, perfil, formato))
