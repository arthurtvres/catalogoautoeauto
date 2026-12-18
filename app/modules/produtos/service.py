"""Regras: monta a resposta (loja, foto, números) a partir das linhas do banco."""
from app.core.config import settings
from app.modules.produtos import consultas, veiculos


def _num(v):
    return None if v is None else float(v)


def _loja(p: dict, loja: str) -> dict:
    return {
        "preco": _num(p[f"preco_{loja}"]),
        "estoque": float(p[f"estoque_{loja}"]),
        "reservado": float(p[f"reservado_{loja}"]),
        "disponivel": float(p[f"disponivel_{loja}"]),
    }


def _foto(cod_produto: str) -> str | None:
    if not settings.fotos_base_url:
        return None
    return f"{settings.fotos_base_url.rstrip('/')}/{cod_produto}.JPG"


def _produto(p: dict) -> dict:
    return {
        "id": p["id"],
        "cod_interno": p["cod_interno"],
        "cod_produto": p["cod_produto"],
        "nome": p["nome"],
        "aplicacao": p["aplicacao"],
        "ref_montadora": p["ref_montadora"],
        "codigo_barras": p["codigo_barras"],
        "marca_id": p["marca_id"],
        "marca": p["marca"],
        "categoria_id": p["categoria_id"],
        "categoria": p["categoria"],
        "grupo_id": p["grupo_id"],
        "grupo": p["grupo"],
        "unidade": p["unidade"],
        "qtd_embalagem": _num(p["qtd_embalagem"]),
        "foto_url": _foto(p["cod_produto"]),
        "imperatriz": _loja(p, "imperatriz"),
        "maraba": _loja(p, "maraba"),
    }


def listar_produtos(busca, categoria_id, grupo_id, marca_id, marca, veiculo, em_estoque, pagina, por_pagina) -> dict:
    total, linhas, aproximada = consultas.listar(
        busca, categoria_id, grupo_id, marca_id, marca, veiculos.padrao(veiculo) if veiculo else None,
        em_estoque, pagina, por_pagina,
    )
    return {
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "aproximada": aproximada,
        "itens": [_produto(p) for p in linhas],
    }


def obter_produto(produto_id: int) -> dict | None:
    p = consultas.buscar_por_id(produto_id)
    return _produto(p) if p else None


def listar_categorias() -> list[dict]:
    return consultas.categorias()


def listar_veiculos(categoria_id=None) -> list[dict]:
    return [{"nome": l["nome"], "qtd_produtos": l["qtd_produtos"]} for l in consultas.contar_veiculos(categoria_id)]


def listar_marcas(categoria_id=None) -> list[dict]:
    return consultas.marcas(categoria_id)


def atualizacao() -> dict:
    s = consultas.ultima_sincronizacao()
    if not s:
        return {"atualizado_em": None, "total": None}
    return {"atualizado_em": s["terminada_em"].isoformat(), "total": s["total"]}
