"""Exportação (Excel/PDF) dos relatórios. Usa o mesmo service da tela, então as permissões valem igual:
coluna sem permissão não entra no arquivo."""
from datetime import date

from app.core import exportar
from app.core.empresas import NOMES
from app.core.exportar import Coluna
from app.modules.relatorios import clientes_service, estoque_service, service, vendedores_service
from app.modules.usuarios.acesso import tem

TUDO = 1_000_000  # sem paginação: o arquivo leva o ranking inteiro


def _cabecalho(empresa: str, r: dict, perfil: dict, filtros: list[str]) -> list[str]:
    linhas = [f"{NOMES[empresa]} · {exportar.nome_mes(r['mes'])} (comparado com {exportar.nome_mes(r['mes_anterior'])})"]
    linhas += filtros
    if r.get("totais"):
        t = r["totais"]
        partes = []
        if t.get("faturamento") is not None:
            partes.append("Faturamento: R$ " + exportar._br(t["faturamento"], 2))
        if t.get("lucro") is not None:
            partes.append("Lucro: R$ " + exportar._br(t["lucro"], 2))
        if partes:
            linhas.append("  ·  ".join(partes))
    linhas.append(f"Gerado em {exportar.agora():%d/%m/%Y %H:%M} por {perfil.get('nome', '')}")
    return linhas


def _arquivo(formato: str, nome: str, empresa: str, mes: date, titulo: str, cabecalho, colunas, linhas):
    dados, media = exportar.gerar(formato, titulo, cabecalho, colunas, linhas)
    return dados, media, f"{nome}-{empresa}-{mes:%Y-%m}.{formato}"


def produtos(empresa: str, mes: date | None, busca: str, ordem: str, crescente: bool, perfil: dict, formato: str):
    r = service.ranking(empresa, mes, busca, 1, TUDO, perfil, ordem, crescente)
    filtros = [f"Filtro: {busca.strip()}"] if busca.strip() else []
    filtros.append(f"Ordenado por: {ordem} ({'menor' if crescente else 'maior'} primeiro)")
    cols = [Coluna("Pos.", "posicao", "inteiro", 6), Coluna("Cód. Prod.", "cod_produto", "texto", 14),
            Coluna("Cód. Interno", "cod_interno", "texto", 14, pdf=False), Coluna("Produto", "nome", "texto", 46),
            Coluna("Marca", "marca", "texto", 18), Coluna("Categoria", "categoria", "texto", 20, pdf=False),
            Coluna("Qtd.", "quantidade", "decimal", 10), Coluna("Qtd. mês anterior", "quantidade_anterior", "decimal", 12, pdf=False),
            Coluna("Variação", "variacao_pct", "pct", 10)]
    if tem(perfil, "ver_faturamento"):
        cols.append(Coluna("Vendido", "valor", "dinheiro", 16))
    if tem(perfil, "ver_lucro"):
        cols.append(Coluna("Lucro", "lucro", "dinheiro", 16))
    if tem(perfil, "ver_faturamento") and tem(perfil, "ver_lucro"):
        cols.append(Coluna("Margem", "margem_pct", "pct", 10))
    return _arquivo(formato, "ranking-produtos", empresa, r["mes"], "Ranking de produtos",
                    _cabecalho(empresa, r, perfil, filtros), cols, r["itens"])


def vendedores(empresa: str, mes: date | None, ordem: str, crescente: bool, perfil: dict, formato: str):
    r = vendedores_service.ranking(empresa, mes, perfil, ordem, crescente)
    filtros = [f"Ordenado por: {ordem} ({'menor' if crescente else 'maior'} primeiro)"]
    fat, luc = tem(perfil, "ver_faturamento"), tem(perfil, "ver_lucro")
    cols = [Coluna("Pos.", "posicao", "inteiro", 6), Coluna("Vendedor", "nome", "texto", 34),
            Coluna("Pedidos", "pedidos", "inteiro", 10), Coluna("Clientes", "clientes", "inteiro", 10, pdf=False),
            Coluna("Qtd. vendida", "quantidade", "decimal", 12, pdf=False)]
    if fat:
        cols += [Coluna("Variação", "variacao_pct", "pct", 10), Coluna("Vendido", "valor", "dinheiro", 16)]
    if luc:
        cols.append(Coluna("Lucro", "lucro", "dinheiro", 16))
    if fat:
        cols.append(Coluna("Ticket médio", "ticket_medio", "dinheiro", 16))
    return _arquivo(formato, "ranking-vendedores", empresa, r["mes"], "Ranking de vendedores",
                    _cabecalho(empresa, r, perfil, filtros), cols, r["itens"])


def _data(d) -> str:
    return f"{d:%d/%m/%Y}" if d else "—"


def _mes_txt(d) -> str:
    return exportar.nome_mes(d) if d else "Sem venda nos meses carregados"


def parados(empresa: str, janela: int, busca: str, ordem: str, crescente: bool, perfil: dict, formato: str):
    r = estoque_service.parados(empresa, janela, busca, 1, TUDO, perfil, ordem, crescente)
    t = r["totais"]
    cab = [f"{NOMES[empresa]} · Produtos com estoque e sem nenhuma venda desde {exportar.nome_mes(r['desde'])} (janela de {janela} meses)"]
    if busca.strip():
        cab.append(f"Filtro: {busca.strip()}")
    resumo = [f"{t['produtos']} produtos", f"{exportar._br(t['unidades'], 0)} unidades"]
    if t["valor_parado"] is not None:
        resumo.append("Valor parado (custo da última compra): R$ " + exportar._br(t["valor_parado"], 2))
        if t["sem_custo"]:
            resumo.append(f"{t['sem_custo']} sem custo conhecido (não somados)")
    cab.append("  ·  ".join(resumo))
    cab.append(f"Gerado em {exportar.agora():%d/%m/%Y %H:%M} por {perfil.get('nome', '')}")
    linhas = [{**i, "venda_txt": _mes_txt(i["ultima_venda"]), "compra_txt": _data(i["ultima_compra"])} for i in r["itens"]]
    cols = [Coluna("Cód. Prod.", "cod_produto", "texto", 14), Coluna("Cód. Interno", "cod_interno", "texto", 14, pdf=False),
            Coluna("Produto", "nome", "texto", 46), Coluna("Marca", "marca", "texto", 18),
            Coluna("Categoria", "categoria", "texto", 20, pdf=False)]
    if r["tem_maraba"]:
        cols += [Coluna("Estoque Imperatriz", "estoque_imperatriz", "decimal", 12, pdf=False),
                 Coluna("Estoque Marabá", "estoque_maraba", "decimal", 12, pdf=False)]
    cols += [Coluna("Estoque", "estoque_total", "decimal", 11), Coluna("Última venda", "venda_txt", "texto", 22)]
    if tem(perfil, "ver_custo"):
        cols += [Coluna("Última compra", "compra_txt", "texto", 14, pdf=False), Coluna("Custo unit.", "custo_unitario", "dinheiro", 14, pdf=False),
                 Coluna("Valor parado", "valor_parado", "dinheiro", 16)]
    dados, media = exportar.gerar(formato, "Estoque parado", cab, cols, linhas)
    return dados, media, f"estoque-parado-{empresa}-{exportar.agora():%Y-%m-%d}.{formato}"


def ruptura(empresa: str, dias: int, situacao: str, busca: str, ordem: str, crescente: bool, perfil: dict, formato: str):
    r = estoque_service.ruptura(empresa, dias, situacao, busca, 1, TUDO, perfil, ordem, crescente)
    t = r["totais"]
    cab = [f"{NOMES[empresa]} · Produtos que vendem com regularidade e estão zerados ou com estoque para até {dias} dias",
           "Giro = média dos meses " + ", ".join(exportar.nome_mes(m) for m in r["meses_base"]) + " · Disponível = estoque − reservado"]
    if busca.strip():
        cab.append(f"Filtro: {busca.strip()}")
    resumo = [f"{t['zerados']} zerados", f"{t['baixos']} com estoque baixo"]
    if t["venda_mensal_em_risco"] is not None:
        resumo.append("Venda média/mês dos zerados: R$ " + exportar._br(t["venda_mensal_em_risco"], 2))
    cab.append("  ·  ".join(resumo))
    cab.append(f"Gerado em {exportar.agora():%d/%m/%Y %H:%M} por {perfil.get('nome', '')}")
    linhas = [{**i, "situacao_txt": "Zerado" if i["situacao"] == "zerado" else "Baixo", "compra_txt": _data(i["ultima_compra"])} for i in r["itens"]]
    cols = [Coluna("Cód. Prod.", "cod_produto", "texto", 14), Coluna("Produto", "nome", "texto", 46), Coluna("Marca", "marca", "texto", 18),
            Coluna("Situação", "situacao_txt", "texto", 11), Coluna("Giro/mês", "giro_mensal", "decimal", 11)]
    if tem(perfil, "ver_faturamento"):
        cols.append(Coluna("Venda/mês", "venda_mensal", "dinheiro", 15))
    if r["tem_maraba"]:
        cols += [Coluna("Disp. Imperatriz", "disp_imperatriz", "decimal", 12), Coluna("Disp. Marabá", "disp_maraba", "decimal", 12)]
    cols += [Coluna("Disp. total", "disp_total", "decimal", 11), Coluna("Cobertura (dias)", "cobertura_dias", "decimal", 12)]
    if tem(perfil, "ver_custo"):
        cols.append(Coluna("Última compra", "compra_txt", "texto", 14))
    dados, media = exportar.gerar(formato, "Ruptura de estoque", cab, cols, linhas)
    return dados, media, f"ruptura-{empresa}-{exportar.agora():%Y-%m-%d}.{formato}"


def clientes(empresa: str, dias: int, pedidos_min: int, busca: str, ordem: str, crescente: bool, perfil: dict, formato: str):
    r = clientes_service.parados(empresa, dias, pedidos_min, busca, 1, TUDO, perfil, ordem, crescente)
    t = r["totais"]
    cab = [f"{NOMES[empresa]} · Clientes sem comprar há {dias} dias ou mais (com pelo menos {pedidos_min} pedido(s) no período)"]
    if busca.strip():
        cab.append(f"Filtro: {busca.strip()}")
    resumo = [f"{t['clientes']} clientes"]
    if t["valor"] is not None:
        resumo.append("Compraram no período: R$ " + exportar._br(t["valor"], 2))
    cab.append("  ·  ".join(resumo))
    cab.append(f"Gerado em {exportar.agora():%d/%m/%Y %H:%M} por {perfil.get('nome', '')}")
    linhas = [{**i, "compra_txt": _data(i["ultima_compra"])} for i in r["itens"]]
    cols = [Coluna("Cód.", "cliente_id", "inteiro", 8), Coluna("Cliente", "nome", "texto", 40), Coluna("E-mail", "email", "texto", 32), Coluna("Telefone", "telefone", "texto", 18),
            Coluna("Última compra", "compra_txt", "texto", 14), Coluna("Dias sem comprar", "dias_sem_comprar", "inteiro", 12),
            Coluna("Pedidos", "pedidos", "inteiro", 10)]
    dados, media = exportar.gerar(formato, "Clientes que pararam de comprar", cab, cols, linhas)
    return dados, media, f"clientes-parados-{empresa}-{exportar.agora():%Y-%m-%d}.{formato}"
