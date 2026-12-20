from datetime import date

from app.core.erros import Recusado
from app.modules.relatorios import repository


def mes_anterior(mes: date) -> date:
    return date(mes.year - 1, 12, 1) if mes.month == 1 else date(mes.year, mes.month - 1, 1)


def _item(l: dict) -> dict:
    qtd = float(l["quantidade"])
    ant = None if l["quantidade_anterior"] is None else float(l["quantidade_anterior"])
    return {
        "posicao": l["posicao"], "produto_id": l["produto_id"], "cod_produto": l["cod_produto"],
        "cod_interno": l["cod_interno"], "nome": l["nome"], "marca": l["marca"], "categoria": l["categoria"],
        "quantidade": qtd, "valor": float(l["valor"]), "lucro": float(l["valor"]) - float(l["custo"]),
        "quantidade_anterior": ant, "posicao_anterior": l["posicao_anterior"],
        "variacao_pct": round((qtd - ant) / ant * 100, 1) if ant else None,
    }


def meses(empresa: str) -> dict:
    return {"meses": repository.meses(empresa)}


def _totais(empresa: str, mes: date) -> dict:
    t = repository.totais(empresa, mes)
    valor, custo = float(t["valor"]), float(t["custo"])
    return {"faturamento": valor, "lucro": valor - custo}


def ranking(empresa: str, mes: date | None, busca: str, pagina: int, por_pagina: int, perfil: dict | None = None,
            ordem: str = "quantidade", crescente: bool = False) -> dict:
    if mes is None:
        disponiveis = repository.meses(empresa)
        if not disponiveis:
            raise Recusado("Ainda não há vendas carregadas. Rode a atualização do sistema.", 404)
        mes = disponiveis[0]
    mes = mes.replace(day=1)
    ant = mes_anterior(mes)
    linhas = repository.ranking(empresa, mes, ant, busca.strip(), por_pagina, (pagina - 1) * por_pagina, ordem, crescente)
    ver_totais = bool(perfil) and perfil["papel"] in ("admin", "geral")  # comprador não recebe estes números
    return {"mes": mes, "mes_anterior": ant, "total": linhas[0]["total"] if linhas else 0,
            "itens": [_item(l) for l in linhas], "totais": _totais(empresa, mes) if ver_totais else None}
