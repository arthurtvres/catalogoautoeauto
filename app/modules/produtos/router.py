"""Rotas do catálogo. Todas exigem login."""
from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.seguranca import usuario_logado
from app.modules.produtos import service, veiculos
from app.modules.produtos.schemas import Atualizacao, Categoria, ListaProdutos, Marca, Produto, Veiculo

router = APIRouter(dependencies=[Depends(usuario_logado)])


@router.get("/produtos", response_model=ListaProdutos)
def listar_produtos(
    busca: str | None = Query(None, description="Nome, códigos, marca, aplicação... (várias palavras = todas)"),
    categoria_id: int | None = None,
    grupo_id: int | None = None,
    marca_id: int | None = None,
    marca: str | None = Query(None, description="Nome exato da marca"),
    veiculo: str | None = Query(None, description="Montadora (veja /veiculos), ex.: Nissan"),
    em_estoque: bool = False,
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(24, ge=1, le=100),
):
    if veiculo and veiculos.padrao(veiculo) is None:
        raise HTTPException(status_code=400, detail="Montadora desconhecida.")
    return service.listar_produtos(busca, categoria_id, grupo_id, marca_id, marca, veiculo, em_estoque, pagina, por_pagina)


@router.get("/produtos/{produto_id}", response_model=Produto)
def obter_produto(produto_id: int):
    produto = service.obter_produto(produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    return produto


@router.get("/categorias", response_model=list[Categoria])
def listar_categorias():
    return service.listar_categorias()


@router.get("/marcas", response_model=list[Marca])
def listar_marcas(categoria_id: int | None = None):
    return service.listar_marcas(categoria_id)


@router.get("/veiculos", response_model=list[Veiculo])
def listar_veiculos(categoria_id: int | None = None):
    return service.listar_veiculos(categoria_id)


@router.get("/atualizacao", response_model=Atualizacao)
def atualizacao():
    return service.atualizacao()
