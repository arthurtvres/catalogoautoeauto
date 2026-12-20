"""Regras: monta a resposta (loja, foto, números) a partir das linhas do banco."""
import re
import time

from app.core import empresas, supabase_api
from app.core.erros import Recusado
from app.modules.produtos import consultas, imagem, repository, veiculos


def _num(v):
    return None if v is None else float(v)


def _loja(p: dict, loja: str) -> dict:
    return {
        "preco": _num(p[f"preco_{loja}"]),
        "estoque": float(p[f"estoque_{loja}"]),
        "reservado": float(p[f"reservado_{loja}"]),
        "disponivel": float(p[f"disponivel_{loja}"]),
    }


def _foto(p: dict) -> str | None:
    if p.get("foto_url"):  # foto enviada pelo comprador
        return p["foto_url"]
    base = empresas.fotos_base_url(p.get("empresa", empresas.PADRAO))
    if not base:
        return None
    return f"{base.rstrip('/')}/{p['cod_produto']}.JPG"


def _pode_ver_compra(perfil: dict | None) -> bool:
    """Custo/compra só para quem tem a permissão ver_custo. Sem perfil = esconde (o padrão é o seguro)."""
    return bool(perfil) and "ver_custo" in (perfil.get("permissoes") or [])


def _ultima_compra(p: dict) -> dict | None:
    if p.get("ultima_compra_data") is None and p.get("ultima_compra_valor") is None:
        return None
    data = p.get("ultima_compra_data")
    return {"data": data.isoformat() if data else None, "valor": _num(p.get("ultima_compra_valor"))}


def _produto(p: dict, ver_compra: bool = False) -> dict:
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
        "foto_url": _foto(p),
        "foto_personalizada": bool(p.get("foto_url")),
        "imperatriz": _loja(p, "imperatriz"),
        "maraba": _loja(p, "maraba") if empresas.tem_maraba(p["empresa"]) else None,
        "ultima_compra": _ultima_compra(p) if ver_compra else None,
    }


def listar_produtos(empresa, busca, categoria_id, grupo_id, marca_id, marca, veiculo, em_estoque, pagina, por_pagina, ordem="relevancia", perfil=None) -> dict:
    ver = _pode_ver_compra(perfil)
    total, linhas, aproximada = consultas.listar(
        empresa, busca, categoria_id, grupo_id, marca_id, marca, veiculos.padrao(veiculo) if veiculo else None,
        em_estoque, pagina, por_pagina, ordem,
    )
    return {
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "aproximada": aproximada,
        "itens": [_produto(p, ver) for p in linhas],
    }


def obter_produto(empresa: str, produto_id: int, perfil: dict | None = None) -> dict | None:
    p = consultas.buscar_por_id(empresa, produto_id)
    return _produto(p, _pode_ver_compra(perfil)) if p else None


def listar_categorias(empresa) -> list[dict]:
    return consultas.categorias(empresa)


def listar_veiculos(empresa, categoria_id=None) -> list[dict]:
    return [{"nome": l["nome"], "qtd_produtos": l["qtd_produtos"]} for l in consultas.contar_veiculos(empresa, categoria_id)]


def listar_marcas(empresa, categoria_id=None) -> list[dict]:
    return consultas.marcas(empresa, categoria_id)


def atualizacao(empresa) -> dict:
    s = consultas.ultima_sincronizacao(empresa)
    total, com_estoque = consultas.contagem_estoque(empresa)
    return {
        "atualizado_em": s["terminada_em"].isoformat() if s else None,
        "total": total,
        "com_estoque": com_estoque,
        "sem_estoque": total - com_estoque,
    }


# ---------- edição (só comprador/admin; o router garante) ----------
_LIMITES = {"nome": 255, "aplicacao": 1000, "marca": 80, "ref_montadora": 300}
_CONTROLE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")  # tira caracteres invisíveis (mantém quebra de linha)


def editar_produto(autor: dict, empresa: str, produto_id: int, dados: dict) -> dict:
    """dados: só os campos que vieram na requisição."""
    campos = {}
    for campo in repository.EDITAVEIS:
        if campo not in dados:
            continue
        valor = _CONTROLE.sub("", dados[campo] or "").strip()
        if campo == "nome":
            valor = " ".join(valor.split())
            if not valor:
                raise Recusado("O nome do produto não pode ficar vazio.")
        elif not valor:
            valor = None
        if valor and len(valor) > _LIMITES[campo]:
            raise Recusado(f"Texto grande demais em \"{campo}\" (máximo {_LIMITES[campo]} letras).")
        campos[campo] = valor
    if not campos:
        raise Recusado("Nada para alterar.")
    if not repository.atualizar_produto(empresa, produto_id, campos, autor["id"]):
        raise Recusado("Produto não encontrado.", 404)
    return obter_produto(empresa, produto_id, autor)


def _apagar_foto_antiga(url: str | None) -> None:
    prefixo = supabase_api.url_publica("")
    if url and url.startswith(prefixo):
        supabase_api.apagar_foto(url[len(prefixo):])


def enviar_foto(autor: dict, empresa: str, produto_id: int, dados: bytes) -> dict:
    atual = repository.foto_atual(empresa, produto_id)
    if atual is None:
        raise Recusado("Produto não encontrado.", 404)
    jpeg = imagem.preparar(dados)
    codigo = re.sub(r"[^A-Za-z0-9_-]", "", atual["cod_produto"]) or str(produto_id)
    prefixo = "" if empresa == empresas.PADRAO else f"{empresa}-"  # códigos do Age se repetem entre empresas
    caminho = f"{prefixo}{codigo}-{int(time.time())}.jpg"  # nome novo a cada envio: não fica foto velha no cache

    url = supabase_api.enviar_foto(caminho, jpeg)
    try:
        repository.definir_foto(empresa, produto_id, url, autor["id"])
    except Exception:
        supabase_api.apagar_foto(caminho)
        raise
    _apagar_foto_antiga(atual["foto_url"])
    return obter_produto(empresa, produto_id, autor)


def remover_foto(autor: dict, empresa: str, produto_id: int) -> dict:
    """Volta para a foto do R2 (a do código do produto)."""
    atual = repository.foto_atual(empresa, produto_id)
    if atual is None:
        raise Recusado("Produto não encontrado.", 404)
    repository.definir_foto(empresa, produto_id, None, autor["id"])
    _apagar_foto_antiga(atual["foto_url"])
    return obter_produto(empresa, produto_id, autor)
