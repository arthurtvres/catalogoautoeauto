"""Regras do botão "Atualizar agora"."""
from app.core.erros import Recusado
from app.modules.sincronizacao import repository

INTERVALO = 300  # segundos entre uma atualização e o próximo pedido (protege o Age)


def estado(empresa: str) -> dict:
    repository.expirar_travados()
    u = repository.ultimo(empresa)
    if not u:
        return {"status": "nenhum", "espera_segundos": 0}
    espera = 0
    if u["segundos_desde_fim"] is not None:
        espera = max(INTERVALO - u["segundos_desde_fim"], 0)
    return {
        "status": u["status"],
        "pedido_por": u["pedido_nome"],
        "mensagem": u["mensagem"],
        "total": u["total"],
        "terminada_em": u["terminada_em"],
        "espera_segundos": espera,
    }


def pedir(perfil: dict, empresa: str) -> dict:
    atual = estado(empresa)
    if atual["status"] in ("pendente", "rodando"):
        return atual  # já tem uma indo: quem clicou junto só acompanha
    if atual["espera_segundos"] > 0:
        minutos = -(-atual["espera_segundos"] // 60)
        raise Recusado(f"Os dados acabaram de ser atualizados. Tente de novo em {minutos} min.", 429)
    if not repository.criar(empresa, perfil["id"], perfil["nome"]):
        return estado(empresa)  # alguém clicou no mesmo instante
    return estado(empresa)
