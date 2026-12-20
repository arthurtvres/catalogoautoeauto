"""Alertas: o que precisa de atenção agora. Cada tipo só aparece para quem tem a permissão do assunto:
ruptura (relatorio_ruptura), produto sem preço (editar_produtos) e sem custo (ver_custo)."""
from app.core import empresas
from app.core.erros import Recusado
from app.modules.alertas import repository
from app.modules.relatorios import estoque_service
from app.modules.usuarios.acesso import tem

DIAS_RUPTURA = 15


def _itens(linhas: list[dict]) -> dict:
    return {"total": linhas[0]["total"] if linhas else 0,
            "itens": [{"produto_id": l["produto_id"], "cod_produto": l["cod_produto"], "nome": l["nome"], "marca": l["marca"],
                       "estoque_imperatriz": float(l["estoque_imperatriz"]), "estoque_maraba": float(l["estoque_maraba"])} for l in linhas]}


def resumo(empresa: str, perfil: dict, limite: int = 50) -> dict:
    """Blocos permitidos + `total` (soma dos avisos). `limite` = quantos itens listar por bloco."""
    blocos: dict = {}
    if tem(perfil, "relatorio_ruptura"):
        try:
            r = estoque_service.ruptura(empresa, DIAS_RUPTURA, "todos", "", 1, limite, perfil, "giro", False)
            blocos["ruptura"] = {"dias": r["dias"], "total": r["total"], "zerados": r["totais"]["zerados"], "baixos": r["totais"]["baixos"],
                                 "itens": r["itens"]}
        except Recusado:  # sem meses fechados carregados ainda: não há o que avisar
            blocos["ruptura"] = {"dias": DIAS_RUPTURA, "total": 0, "zerados": 0, "baixos": 0, "itens": []}
    if tem(perfil, "editar_produtos"):
        blocos["sem_preco"] = _itens(repository.sem_preco(empresa, empresas.tem_maraba(empresa), limite))
    if tem(perfil, "ver_custo"):
        blocos["sem_custo"] = _itens(repository.sem_custo(empresa, limite))
    return {"total": sum(b["total"] for b in blocos.values()), "blocos": blocos}
