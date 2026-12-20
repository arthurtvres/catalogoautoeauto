"""Estoque parado e ruptura (regras e permissões). Os números vêm de estoque_repository."""
from datetime import date

from app.core import empresas
from app.core.erros import Recusado
from app.core.exportar import agora
from app.modules.relatorios import estoque_repository as repo
from app.modules.usuarios.acesso import tem


def _mes_corrente() -> date:
    return agora().date().replace(day=1)


def _voltar_meses(mes: date, n: int) -> date:
    total = mes.year * 12 + (mes.month - 1) - n
    return date(total // 12, total % 12 + 1, 1)


def _f(v):
    return None if v is None else float(v)


def parados(empresa: str, janela: int, busca: str, pagina: int, por_pagina: int, perfil: dict | None,
            ordem: str = "valor", crescente: bool = False) -> dict:
    custo = tem(perfil, "ver_custo")
    if janela not in (3, 6, 12):
        raise Recusado("Escolha 3, 6 ou 12 meses.", 422)
    if ordem == "valor" and not custo:
        raise Recusado("Você não tem permissão para ordenar por essa coluna.", 403)
    primeiro = repo.primeiro_mes(empresa)
    if primeiro is None:
        raise Recusado("Ainda não há vendas carregadas. Rode a atualização do sistema.", 404)
    corte = _voltar_meses(_mes_corrente(), janela)
    if primeiro > corte:  # sem histórico suficiente, todo produto pareceria parado
        raise Recusado(f"Só há vendas carregadas a partir de {primeiro:%m/%Y}; escolha uma janela menor.", 409)
    linhas = repo.parados(empresa, corte, busca.strip(), por_pagina, (pagina - 1) * por_pagina, ordem, crescente)
    t = repo.totais_parados(empresa, corte)
    itens = [{
        "produto_id": l["produto_id"], "cod_produto": l["cod_produto"], "cod_interno": l["cod_interno"], "nome": l["nome"],
        "marca": l["marca"], "categoria": l["categoria"],
        "estoque_imperatriz": float(l["estoque_imperatriz"]), "estoque_maraba": float(l["estoque_maraba"]),
        "estoque_total": float(l["estoque_total"]), "ultima_venda": l["ultima_venda"],
        "ultima_compra": l["ultima_compra"] if custo else None,
        "custo_unitario": _f(l["custo_unitario"]) if custo else None,
        "valor_parado": _f(l["valor_parado"]) if custo else None,
    } for l in linhas]
    return {"janela": janela, "desde": corte, "tem_maraba": empresas.tem_maraba(empresa),
            "total": linhas[0]["total"] if linhas else 0, "itens": itens,
            "totais": {"produtos": t["produtos"], "unidades": float(t["unidades"]),
                       "valor_parado": float(t["valor"]) if custo else None, "sem_custo": t["sem_custo"] if custo else None}}


def ruptura(empresa: str, dias: int, situacao: str, busca: str, pagina: int, por_pagina: int, perfil: dict | None,
            ordem: str = "giro", crescente: bool = False) -> dict:
    fat, custo = tem(perfil, "ver_faturamento"), tem(perfil, "ver_custo")
    if dias not in (7, 15, 30):
        raise Recusado("Escolha 7, 15 ou 30 dias.", 422)
    if ordem == "venda" and not fat:
        raise Recusado("Você não tem permissão para ordenar por essa coluna.", 403)
    corrente = _mes_corrente()
    base = repo.meses_base_ruptura(empresa, corrente)
    if not base:
        raise Recusado("Ainda não há meses fechados de vendas carregados. Rode a atualização do sistema.", 404)
    linhas = repo.ruptura(empresa, corrente, dias, situacao, busca.strip(), por_pagina, (pagina - 1) * por_pagina, ordem, crescente)
    t = repo.totais_ruptura(empresa, corrente, dias)
    itens = [{
        "produto_id": l["produto_id"], "cod_produto": l["cod_produto"], "cod_interno": l["cod_interno"], "nome": l["nome"],
        "marca": l["marca"], "categoria": l["categoria"], "giro_mensal": round(float(l["giro_mensal"]), 1),
        "venda_mensal": round(float(l["venda_mensal"]), 2) if fat else None,
        "disp_imperatriz": float(l["disp_imperatriz"]), "disp_maraba": float(l["disp_maraba"]),
        "disp_total": float(l["disp_total"]),
        "cobertura_dias": round(float(l["cobertura_dias"]), 1) if l["situacao"] == "baixo" else None,
        "situacao": l["situacao"], "ultima_compra": l["ultima_compra"] if custo else None,
    } for l in linhas]
    return {"dias": dias, "meses_base": sorted(base), "tem_maraba": empresas.tem_maraba(empresa),
            "total": linhas[0]["total"] if linhas else 0, "itens": itens,
            "totais": {"zerados": t["zerados"], "baixos": t["baixos"],
                       "venda_mensal_em_risco": float(t["venda_em_risco"]) if fat else None}}
