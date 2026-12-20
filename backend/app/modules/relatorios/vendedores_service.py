from datetime import date

from app.core.erros import Recusado
from app.modules.relatorios import vendedores_repository as repository
from app.modules.relatorios.service import mes_anterior
from app.modules.usuarios.acesso import tem


def _item(l: dict, fat: bool = True, luc: bool = True) -> dict:
    valor, custo, pedidos = float(l["valor"]), float(l["custo"]), int(l["pedidos"])
    ant = None if l["valor_anterior"] is None else float(l["valor_anterior"])
    return {
        "posicao": l["posicao"], "vendedor_id": l["vendedor_id"], "nome": l["nome"],
        "pedidos": pedidos, "quantidade": float(l["quantidade"]), "clientes": int(l["clientes"]),
        "valor": valor if fat else None, "lucro": valor - custo if luc else None,
        "ticket_medio": (valor / pedidos if pedidos else 0.0) if fat else None,
        "valor_anterior": ant if fat else None, "posicao_anterior": l["posicao_anterior"],
        "variacao_pct": round((valor - ant) / ant * 100, 1) if ant and fat else None,  # variação é do valor vendido
    }


def meses(empresa: str) -> dict:
    return {"meses": repository.meses(empresa)}


def ranking(empresa: str, mes: date | None, perfil: dict | None, ordem: str, crescente: bool) -> dict:
    fat, luc = tem(perfil, "ver_faturamento"), tem(perfil, "ver_lucro")
    if (ordem in ("valor", "variacao") and not fat) or (ordem == "lucro" and not luc):
        raise Recusado("Você não tem permissão para ordenar por essa coluna.", 403)
    if mes is None:
        disponiveis = repository.meses(empresa)
        if not disponiveis:
            raise Recusado("Ainda não há vendas por vendedor carregadas. Rode a atualização do sistema.", 404)
        mes = disponiveis[0]
    mes = mes.replace(day=1)
    ant = mes_anterior(mes)
    linhas = repository.ranking(empresa, mes, ant, ordem, crescente)
    itens = [_item(l, fat, luc) for l in linhas]
    totais = None
    if tem(perfil, "ver_totais") and (fat or luc):
        totais = {"faturamento": sum(float(l["valor"]) for l in linhas) if fat else None,
                  "lucro": sum(float(l["valor"]) - float(l["custo"]) for l in linhas) if luc else None}
    return {"mes": mes, "mes_anterior": ant, "total": len(itens), "itens": itens, "totais": totais}
