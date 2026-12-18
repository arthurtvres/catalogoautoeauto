"""Atende o botão "Atualizar agora" do site. A tarefa do Windows chama isto a cada minuto.

Se não há pedido, não faz nada (1 consulta rápida). Se há, sincroniza e anota o resultado
para o site mostrar. Detalhes de erro vão só para logs/pedidos.log (o site mostra texto simples).

Rodar na mão: python -m app.scripts.atender_pedidos
"""
import logging
from pathlib import Path

from app.core.banco_sistema import fechar
from app.modules.sincronizacao import repository
from app.scripts import sincronizar

PASTA_LOG = Path(__file__).resolve().parents[2] / "logs"
log = logging.getLogger("pedidos")


def _configurar_log():
    PASTA_LOG.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=PASTA_LOG / "pedidos.log", encoding="utf-8", level=logging.INFO,
        format="%(asctime)s  %(levelname)s  %(message)s",
    )


def atender() -> bool:
    """True se atendeu um pedido."""
    repository.criar_tabelas()
    pedido = repository.reivindicar()
    if not pedido:
        return False
    pid, empresa = pedido["id"], pedido["empresa"]
    log.info("pedido %s (%s): começou", pid, empresa)
    try:
        total, removidos = sincronizar.executar(empresa)
    except SystemExit as erro:  # recusas "esperadas" (trava, poucos produtos)
        log.warning("pedido %s: %s", pid, erro)
        repository.concluir(pid, False, str(erro))
    except Exception:
        log.exception("pedido %s: falhou", pid)
        repository.concluir(pid, False, "Não consegui ler o sistema agora. Tente de novo em alguns minutos.")
    else:
        log.info("pedido %s: ok (%s produtos, %s removidos)", pid, total, removidos)
        repository.concluir(pid, True, "Preço, estoque e última compra atualizados.", total)
    return True


def main():
    _configurar_log()
    try:
        atender()
    except Exception:
        log.exception("erro ao olhar a fila")
    finally:
        fechar()


if __name__ == "__main__":
    main()
