"""Leitura dos produtos no AGE (só leitura). Nada daqui grava no AGE.

Regras (conferidas no banco):
- produto ativo: f_situacao='A', f_excluido='N', f_vendabloq='N', f_servico='N'
- código do produto (e da foto) = produto.c_codigo ; código interno = produto.c_codigoreduzido
- preço por loja: lista 1 (LISTA IMPERATRIZ) e lista 2 (LISTA MARABA) -> preco.n_precovenda
- estoque por local: 1 = Imperatriz, 2 = Marabá (os dois com f_estoquevenda='S')
- custo (ultima_compra_valor): produto.n_precocusto (o "Prc.Custo Últ.Compra" da tela do Age); se vazio, cai no valor abaixo.
- data e fallback da última compra: nota de entrada mais recente (itemnfentrada + nfentrada), preço unitário
  (confere com produto.n_ultimoprecocompra em 99% e produto.d_ultcompra vem vazio em ~40%)
- categoria = grupo raiz (178 raízes); subgrupo = filho da raiz (564). A árvore tem 2 níveis.
"""
import re

from app.core import empresas
from app.core.database import conectar

LISTA_IMPERATRIZ = 1
LISTA_MARABA = 2
LOCAL_IMPERATRIZ = 1
LOCAL_MARABA = 2

COLUNAS = [
    "id", "cod_interno", "cod_produto", "nome", "aplicacao", "ref_montadora",
    "codigo_barras", "marca_id", "marca", "categoria_id", "categoria",
    "grupo_id", "grupo", "unidade", "qtd_embalagem", "preco_imperatriz",
    "preco_maraba", "estoque_imperatriz", "reservado_imperatriz",
    "estoque_maraba", "reservado_maraba", "ultima_compra_data", "ultima_compra_valor", "brinde",
]

SQL_PRODUTOS = """
SELECT p.i_cdproduto                AS id,
       p.c_codigoreduzido           AS cod_interno,
       p.c_codigo                   AS cod_produto,
       p.c_descricao                AS nome,
       p.c_aplicacao                AS aplicacao,
       p.c_cdmontadora              AS ref_montadora,
       p.c_cdbarras                 AS codigo_barras,
       p.i_cdmarca                  AS marca_id,
       m.c_descricao                AS marca,
       COALESCE(gp.i_cdgrupo, g.i_cdgrupo)       AS categoria_id,
       COALESCE(gp.c_descricao, g.c_descricao)   AS categoria,
       CASE WHEN gp.i_cdgrupo IS NOT NULL THEN g.i_cdgrupo END    AS grupo_id,
       CASE WHEN gp.i_cdgrupo IS NOT NULL THEN g.c_descricao END  AS grupo,
       u.c_cdunidade                AS unidade,
       p.i_qtembalagem              AS qtd_embalagem,
       pr1.n_precovenda             AS preco_imperatriz,
       pr2.n_precovenda             AS preco_maraba,
       COALESCE(e1.qtd, 0)          AS estoque_imperatriz,
       COALESCE(e1.reservado, 0)    AS reservado_imperatriz,
       COALESCE(e2.qtd, 0)          AS estoque_maraba,
       COALESCE(e2.reservado, 0)    AS reservado_maraba,
       COALESCE(uc.data, p.d_ultcompra)                              AS ultima_compra_data,
       -- custo = "Prc.Custo Últ.Compra" do Age (produto.n_precocusto); sem ele, preço da última nota de entrada
       COALESCE(NULLIF(p.n_precocusto, 0), uc.valor, NULLIF(p.n_ultimoprecocompra, 0)) AS ultima_compra_valor,
       (p.f_brinde = 'S')                                            AS brinde
FROM produto p
LEFT JOIN (
    -- última entrada (compra) de cada produto: nota mais recente, em qualquer empresa.
    -- Fora: bonificação/amostra (CFOP 1910/1911/2910/2911) e nota que não está fechada/baixada.
    SELECT DISTINCT ON (i.i_cdproduto)
           i.i_cdproduto, n.d_entrada::date AS data, i.n_prcunitario AS valor
    FROM itemnfentrada i
    JOIN nfentrada n ON n.i_cdnfentrada = i.i_cdnfentrada
    WHERE n.f_fechado IN ('S', 'B')
      AND n.i_cfop NOT IN (1910, 1911, 2910, 2911)
      AND i.n_prcunitario > 0
    ORDER BY i.i_cdproduto, n.d_entrada DESC, n.i_cdnfentrada DESC
) uc ON uc.i_cdproduto = p.i_cdproduto
LEFT JOIN marca_produto m  ON m.i_cdmarca   = p.i_cdmarca
LEFT JOIN grupoproduto  g  ON g.i_cdgrupo   = p.i_cdgrupo
LEFT JOIN grupoproduto  gp ON gp.c_cdcomplgrupo = g.c_cdcomplgrupopai
                          AND g.c_cdcomplgrupopai <> ''
LEFT JOIN unidade       u  ON u.i_cdunidade = p.i_cdunidade
LEFT JOIN preco         pr1 ON pr1.i_cdproduto = p.i_cdproduto
                           AND pr1.i_cdlista_preco = %(lista_imp)s
LEFT JOIN preco         pr2 ON pr2.i_cdproduto = p.i_cdproduto
                           AND pr2.i_cdlista_preco = %(lista_mar)s
LEFT JOIN (SELECT i_cdproduto, SUM(n_qtdestoque) AS qtd, SUM(n_reservadosaida) AS reservado
           FROM estoque WHERE i_cdlocal_estoque = %(imp)s GROUP BY i_cdproduto) e1
       ON e1.i_cdproduto = p.i_cdproduto
LEFT JOIN (SELECT i_cdproduto, SUM(n_qtdestoque) AS qtd, SUM(n_reservadosaida) AS reservado
           FROM estoque WHERE i_cdlocal_estoque = %(mar)s GROUP BY i_cdproduto) e2
       ON e2.i_cdproduto = p.i_cdproduto
WHERE p.f_situacao = 'A' AND p.f_excluido = 'N'
  AND p.f_vendabloq = 'N' AND p.f_servico = 'N'
ORDER BY p.i_cdproduto
"""

# aplicação que é só lixo de cadastro: ".", ". 005232", "-"
_LIXO_APLICACAO = re.compile(r"^[\s.\-]*\d*[\s.\-]*$")


# Nome da própria empresa: no Age quase todo produto vem com essa "marca",
# então ela não ajuda a filtrar. Tratamos como "sem marca".
MARCAS_IGNORADAS = {"AUTO NORTE"}


def _limpar(texto):
    """Tira quebras de linha (\\r, \\n) e espaços repetidos."""
    texto = " ".join(str(texto).split()) if texto else ""
    return texto or None


def _limpar_aplicacao(texto):
    texto = _limpar(texto)
    if texto is None or _LIXO_APLICACAO.match(texto):
        return None
    return texto


def _preco(valor):
    """Preço com 2 casas; 0 ou vazio vira None (mostrar 'sob consulta')."""
    if not valor:
        return None
    return round(valor, 2)


def _tratar(linha):
    linha["nome"] = _limpar(linha["nome"])
    linha["aplicacao"] = _limpar_aplicacao(linha["aplicacao"])
    linha["ref_montadora"] = _limpar(linha["ref_montadora"])
    linha["cod_interno"] = _limpar(linha["cod_interno"]) or str(linha["id"])
    linha["cod_produto"] = _limpar(linha["cod_produto"]) or linha["cod_interno"]
    linha["marca"] = _limpar(linha["marca"])
    if linha["marca"] and linha["marca"].upper() in MARCAS_IGNORADAS:
        linha["marca"] = None
        linha["marca_id"] = None
    linha["preco_imperatriz"] = _preco(linha["preco_imperatriz"])
    linha["preco_maraba"] = _preco(linha["preco_maraba"])
    valor = linha["ultima_compra_valor"]
    linha["ultima_compra_valor"] = round(valor, 4) if valor else None  # 4 casas: tem item de R$ 0,6385
    return {coluna: linha[coluna] for coluna in COLUNAS}


def buscar_produtos(empresa: str = empresas.PADRAO):
    if not empresas.configurada(empresa):
        raise SystemExit(f"{empresas.NOMES[empresa]} ainda não está configurada nesta máquina (faltam as variáveis do banco no .env).")
    params = {
        "lista_imp": LISTA_IMPERATRIZ, "lista_mar": LISTA_MARABA,
        "imp": LOCAL_IMPERATRIZ, "mar": LOCAL_MARABA,
    }
    with conectar(empresa) as con:
        linhas = con.execute(SQL_PRODUTOS, params).fetchall()
    produtos = [_tratar(linha) for linha in linhas]
    for p in produtos:
        p["empresa"] = empresa
    return produtos
