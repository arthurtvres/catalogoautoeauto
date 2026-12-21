"""Clientes que pararam de comprar: última compra há N dias ou mais, entre os que compraram pelo menos X vezes no período.
Valor comprado só aparece para quem tem ver_faturamento (e ordenar por ele também exige)."""
from datetime import date, timedelta

from app.core.erros import Recusado
from app.modules.relatorios import clientes_repository as repository
from app.modules.usuarios.acesso import tem

DIAS = (30, 60, 90)
PEDIDOS_MIN = (1, 2, 3, 5)


def _nome(l: dict) -> str:
    return (l["fantasia"] or "").strip() or (l["nome"] or "").strip() or f"Cliente {l['cliente_id']}"


def parados(empresa: str, dias: int, pedidos_min: int, busca: str, pagina: int, por_pagina: int, perfil: dict,
            ordem: str = "valor", crescente: bool = False, hoje: date | None = None) -> dict:
    if dias not in DIAS:
        raise Recusado("Escolha 30, 60 ou 90 dias.", 422)
    if pedidos_min not in PEDIDOS_MIN:
        raise Recusado("Escolha 1, 2, 3 ou 5 pedidos no mínimo.", 422)
    fat = tem(perfil, "ver_faturamento")
    if ordem == "valor" and not fat:
        raise Recusado("Você não tem permissão para ordenar por essa coluna.", 403)
    if not repository.tem_dados(empresa):
        raise Recusado("Ainda não há dados de clientes. Use “Atualizar agora” no menu para carregar.", 404)
    hoje = hoje or date.today()
    corte = hoje - timedelta(days=dias)
    busca = busca.strip()
    linhas = repository.parados(empresa, corte, pedidos_min, busca, por_pagina, (pagina - 1) * por_pagina, ordem, crescente)
    t = repository.totais(empresa, corte, pedidos_min, busca)
    itens = []
    for l in linhas:
        valor, pedidos = float(l["valor"]), l["pedidos"]
        itens.append({
            "cliente_id": l["cliente_id"], "nome": _nome(l), "email": (l["email"] or "").strip() or None, "telefone": (l["telefone"] or "").strip() or None,
            "ultima_compra": l["ultima_compra"], "dias_sem_comprar": (hoje - l["ultima_compra"]).days,
            "pedidos": pedidos, "valor": valor if fat else None, "ticket_medio": round(valor / pedidos, 2) if fat and pedidos else None,
        })
    return {"dias": dias, "pedidos_min": pedidos_min, "dados_desde": repository.desde(empresa),
            "total": linhas[0]["total"] if linhas else 0, "itens": itens,
            "totais": {"clientes": t["clientes"], "valor": float(t["valor"]) if fat else None}}
