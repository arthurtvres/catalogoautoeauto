from datetime import date

from app.core.erros import Recusado
from app.modules.relatorios import repository
from app.modules.usuarios.acesso import tem


def mes_anterior(mes: date) -> date:
    return date(mes.year - 1, 12, 1) if mes.month == 1 else date(mes.year, mes.month - 1, 1)


def _permitir(perfil: dict | None, ordem: str) -> tuple[bool, bool]:
    """(ver faturamento, ver lucro). Ordenar por uma coluna escondida também é recusado (revelaria a ordem)."""
    fat = tem(perfil, "ver_faturamento")
    luc = tem(perfil, "ver_lucro")
    if (ordem == "valor" and not fat) or (ordem == "lucro" and not luc) or (ordem == "margem" and not (fat and luc)):
        raise Recusado("Você não tem permissão para ordenar por essa coluna.", 403)
    return fat, luc


def _item(l: dict, fat: bool = True, luc: bool = True) -> dict:
    qtd = float(l["quantidade"])
    ant = None if l["quantidade_anterior"] is None else float(l["quantidade_anterior"])
    return {
        "posicao": l["posicao"], "produto_id": l["produto_id"], "cod_produto": l["cod_produto"],
        "cod_interno": l["cod_interno"], "nome": l["nome"], "marca": l["marca"], "categoria": l["categoria"],
        "quantidade": qtd, "valor": float(l["valor"]) if fat else None,
        "lucro": float(l["valor"]) - float(l["custo"]) if luc else None,
        "margem_pct": round((float(l["valor"]) - float(l["custo"])) / float(l["valor"]) * 100, 1) if fat and luc and float(l["valor"]) > 0 else None,
        "quantidade_anterior": ant, "posicao_anterior": l["posicao_anterior"],
        "variacao_pct": round((qtd - ant) / ant * 100, 1) if ant else None,
    }


def meses(empresa: str) -> dict:
    return {"meses": repository.meses(empresa)}


def _totais(empresa: str, mes: date, fat: bool, luc: bool) -> dict | None:
    if not (fat or luc):
        return None
    t = repository.totais(empresa, mes)
    valor, custo = float(t["valor"]), float(t["custo"])
    return {"faturamento": valor if fat else None, "lucro": valor - custo if luc else None}


def ranking(empresa: str, mes: date | None, busca: str, pagina: int, por_pagina: int, perfil: dict | None = None,
            ordem: str = "quantidade", crescente: bool = False) -> dict:
    fat, luc = _permitir(perfil, ordem)
    if mes is None:
        disponiveis = repository.meses(empresa)
        if not disponiveis:
            raise Recusado("Ainda não há vendas carregadas. Rode a atualização do sistema.", 404)
        mes = disponiveis[0]
    mes = mes.replace(day=1)
    ant = mes_anterior(mes)
    linhas = repository.ranking(empresa, mes, ant, busca.strip(), por_pagina, (pagina - 1) * por_pagina, ordem, crescente)
    totais = _totais(empresa, mes, fat, luc) if tem(perfil, "ver_totais") else None
    return {"mes": mes, "mes_anterior": ant, "total": linhas[0]["total"] if linhas else 0,
            "itens": [_item(l, fat, luc) for l in linhas], "totais": totais}
