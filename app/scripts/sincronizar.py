"""Job diário: lê produtos, preços e estoque do AGE e atualiza o Supabase.

Rodar: python -m app.scripts.sincronizar
(agendar 1x por dia, de madrugada, numa máquina que enxergue o AGE)
"""
from datetime import datetime

from app.core.banco_sistema import fechar
from app.modules.produtos import age, repository

# Trava de segurança: se o AGE devolver pouca coisa (banco errado, erro de
# conexão), não apaga o catálogo.
MINIMO_ESPERADO = 1000


def main():
    inicio = datetime.now().replace(microsecond=0)
    repository.criar_tabelas()

    produtos = age.buscar_produtos()
    if len(produtos) < MINIMO_ESPERADO:
        raise SystemExit(
            f"Só vieram {len(produtos)} produtos do AGE (esperado >= {MINIMO_ESPERADO}). "
            "Nada foi alterado."
        )

    removidos = repository.gravar_produtos(produtos)
    fim = datetime.now().replace(microsecond=0)
    repository.registrar_sincronizacao(inicio, fim, len(produtos), removidos)
    fechar()
    print(f"Pronto: {len(produtos)} produtos gravados, {removidos} removidos ({fim - inicio}).")


if __name__ == "__main__":
    main()
