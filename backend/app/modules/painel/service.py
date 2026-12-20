"""Painel inicial: junta resumos dos relatórios. Cada bloco só aparece se a pessoa tem a permissão do relatório (e vem
mascarado pelo mesmo service do relatório). Bloco sem dados carregados vira None, em vez de derrubar a tela toda."""
from app.core.erros import Recusado
from app.modules.alertas import service as alertas_service
from app.modules.relatorios import estoque_service, repository, service, vendedores_service
from app.modules.usuarios.acesso import tem

TOP = 5


def _tentar(funcao):
    try:
        return funcao()
    except Recusado:
        return None


def _vendas(empresa: str, perfil: dict) -> dict | None:
    """Faturamento e lucro do mês mais recente contra o anterior (precisa de ver_totais)."""
    fat, luc = tem(perfil, "ver_faturamento"), tem(perfil, "ver_lucro")
    if not (tem(perfil, "ver_totais") and (fat or luc)):
        return None
    disponiveis = repository.meses(empresa)
    if not disponiveis:
        return None
    mes = disponiveis[0]
    ant = service.mes_anterior(mes)
    atual, antes = service._totais(empresa, mes, fat, luc), service._totais(empresa, ant, fat, luc)

    def variacao(chave):
        a, b = (atual or {}).get(chave), (antes or {}).get(chave)
        return round((a - b) / b * 100, 1) if a is not None and b else None

    return {"mes": mes, "mes_anterior": ant, "faturamento": atual["faturamento"], "lucro": atual["lucro"],
            "faturamento_anterior": antes["faturamento"] if antes else None, "lucro_anterior": antes["lucro"] if antes else None,
            "variacao_faturamento": variacao("faturamento"), "variacao_lucro": variacao("lucro")}


def resumo(empresa: str, perfil: dict) -> dict:
    custo = tem(perfil, "ver_custo")
    fat = tem(perfil, "ver_faturamento")
    blocos: dict = {"vendas": _tentar(lambda: _vendas(empresa, perfil))}
    if tem(perfil, "relatorio_produtos"):
        blocos["produtos"] = _tentar(lambda: service.ranking(empresa, None, "", 1, TOP, perfil, "quantidade", False))
    if tem(perfil, "relatorio_vendedores"):
        r = _tentar(lambda: vendedores_service.ranking(empresa, None, perfil, "valor" if fat else "quantidade", False))
        blocos["vendedores"] = r and {**r, "itens": r["itens"][:TOP]}
    if tem(perfil, "relatorio_estoque_parado"):
        blocos["estoque_parado"] = _tentar(lambda: estoque_service.parados(
            empresa, 6, "", 1, TOP, perfil, "valor" if custo else "estoque", False))
    if tem(perfil, "relatorio_ruptura"):
        blocos["ruptura"] = _tentar(lambda: estoque_service.ruptura(
            empresa, 15, "todos", "", 1, TOP, perfil, "venda" if fat else "giro", False))
    if any(tem(perfil, c) for c in ("relatorio_ruptura", "editar_produtos", "ver_custo")):
        blocos["alertas"] = {"total": alertas_service.resumo(empresa, perfil, 1)["total"]}
    return blocos
