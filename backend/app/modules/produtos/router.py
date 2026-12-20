"""Rotas do catálogo. Todas exigem login; editar exige comprador ou admin."""
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile

from app.modules.produtos import imagem, service, veiculos
from app.modules.produtos.schemas import (
    Atualizacao, Categoria, EdicaoProduto, ListaProdutos, Marca, Produto, Veiculo,
)
from app.modules.usuarios.acesso import empresa_atual, exige_permissao, perfil_logado

# Ver o catálogo: qualquer usuário ativo (vendedor, comprador, admin).
# Editar produto/foto: quem tem a permissão editar_produtos.
router = APIRouter(dependencies=[Depends(perfil_logado)])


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
    ordem: Literal["relevancia", "nome_asc", "nome_desc", "preco_asc", "preco_desc"] = Query(
        "relevancia", description="relevancia = melhor resultado da busca (sem busca: A a Z)"
    ),
    perfil: dict = Depends(perfil_logado),
    empresa: str = Depends(empresa_atual),
):
    if veiculo and veiculos.padrao(veiculo) is None:
        raise HTTPException(status_code=400, detail="Montadora desconhecida.")
    return service.listar_produtos(empresa, busca, categoria_id, grupo_id, marca_id, marca, veiculo, em_estoque, pagina, por_pagina, ordem, perfil)


@router.get("/produtos/{produto_id}", response_model=Produto)
def obter_produto(produto_id: int, perfil: dict = Depends(perfil_logado), empresa: str = Depends(empresa_atual)):
    produto = service.obter_produto(empresa, produto_id, perfil)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    return produto


@router.patch("/produtos/{produto_id}", response_model=Produto)
def editar_produto(produto_id: int, dados: EdicaoProduto, perfil: dict = Depends(exige_permissao("editar_produtos")), empresa: str = Depends(empresa_atual)):
    return service.editar_produto(perfil, empresa, produto_id, dados.model_dump(exclude_unset=True))


@router.post("/produtos/{produto_id}/foto", response_model=Produto)
def enviar_foto(produto_id: int, arquivo: UploadFile = File(...), perfil: dict = Depends(exige_permissao("editar_produtos")), empresa: str = Depends(empresa_atual)):
    # lê um byte a mais que o limite só para saber se passou
    return service.enviar_foto(perfil, empresa, produto_id, arquivo.file.read(imagem.MAX_BYTES + 1))


@router.delete("/produtos/{produto_id}/foto", response_model=Produto)
def remover_foto(produto_id: int, perfil: dict = Depends(exige_permissao("editar_produtos")), empresa: str = Depends(empresa_atual)):
    return service.remover_foto(perfil, empresa, produto_id)


@router.get("/categorias", response_model=list[Categoria])
def listar_categorias(empresa: str = Depends(empresa_atual)):
    return service.listar_categorias(empresa)


@router.get("/marcas", response_model=list[Marca])
def listar_marcas(categoria_id: int | None = None, empresa: str = Depends(empresa_atual)):
    return service.listar_marcas(empresa, categoria_id)


@router.get("/veiculos", response_model=list[Veiculo])
def listar_veiculos(categoria_id: int | None = None, empresa: str = Depends(empresa_atual)):
    return service.listar_veiculos(empresa, categoria_id)


@router.get("/atualizacao", response_model=Atualizacao)
def atualizacao(empresa: str = Depends(empresa_atual)):
    return service.atualizacao(empresa)
