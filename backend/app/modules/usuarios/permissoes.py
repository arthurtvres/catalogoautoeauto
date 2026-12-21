"""Permissões (funções liberadas) de cada usuário.

Cada FUNÇÃO (papel: admin, geral, comprador, vendedor) tem um conjunto padrão. O admin pode personalizar
o de um usuário (tabela perfil, coluna permissoes). Coluna vazia (NULL) = usa o padrão da função.
O admin sempre tem tudo e não é personalizável.
"""

# (chave, texto na tela, grupo). A ordem daqui é a ordem na tela.
CATALOGO = [
    ("relatorio_produtos", "Relatório: ranking de produtos", "Relatórios"),
    ("relatorio_vendedores", "Relatório: ranking de vendedores", "Relatórios"),
    ("relatorio_estoque_parado", "Relatório: estoque parado", "Relatórios"),
    ("relatorio_ruptura", "Relatório: ruptura de estoque", "Relatórios"),
    ("relatorio_clientes", "Relatório: clientes que pararam de comprar", "Relatórios"),
    ("ver_faturamento", "Ver faturamento (valor vendido)", "Relatórios"),
    ("ver_lucro", "Ver lucro", "Relatórios"),
    ("ver_totais", "Ver totais do mês (cards de faturamento e lucro)", "Relatórios"),
    ("ver_custo", "Ver custo e última compra dos produtos", "Catálogo"),
    ("editar_produtos", "Editar produtos e fotos", "Catálogo"),
]
CHAVES = [c[0] for c in CATALOGO]

PADRAO = {
    "admin": set(CHAVES),
    "geral": {"relatorio_produtos", "relatorio_vendedores", "relatorio_estoque_parado", "relatorio_ruptura", "relatorio_clientes", "ver_faturamento", "ver_lucro", "ver_totais", "ver_custo"},
    "comprador": {"relatorio_produtos", "relatorio_vendedores", "relatorio_estoque_parado", "relatorio_ruptura", "ver_faturamento", "ver_lucro", "ver_custo", "editar_produtos"},
    "vendedor": set(),
}


def efetivas(papel: str, personalizadas) -> list[str]:
    """Lista final (na ordem do catálogo). Admin: tudo, sempre."""
    if papel == "admin":
        return list(CHAVES)
    base = PADRAO.get(papel, set()) if personalizadas is None else set(personalizadas)
    return [c for c in CHAVES if c in base]


def validar(lista) -> list[str]:
    """Só chaves conhecidas, sem repetir, na ordem do catálogo. Chave desconhecida = erro."""
    desconhecidas = set(lista) - set(CHAVES)
    if desconhecidas:
        raise ValueError(f"Permissão desconhecida: {sorted(desconhecidas)[0]}")
    return [c for c in CHAVES if c in set(lista)]
