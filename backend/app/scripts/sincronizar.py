"""Job de sincronização: lê produtos, preços, estoque e última compra do AGE e atualiza o Supabase.

Rodar: python -m app.scripts.sincronizar
Quem chama: a tarefa diária do Windows (sincronizar_diario.ps1) e o botão do site
(atender_pedidos.py). Os dois nunca rodam juntos: o segundo desiste (trava no banco).
"""
from datetime import date, datetime

from app.core import empresas
from app.core.banco_sistema import conectar_sistema, fechar
from app.modules.produtos import age, repository
from app.modules.relatorios import age as vendas_age, repository as vendas, vendedores_repository as vendas_vendedor, clientes_repository as vendas_clientes
from app.modules.sincronizacao import repository as pedidos
from app.modules.usuarios import repository as usuarios

# Trava de segurança: se o AGE devolver pouca coisa (banco errado, erro de
# conexão), não apaga o catálogo.
MINIMO_ESPERADO = 1000
_TRAVA = 727001  # número qualquer; somado ao índice da empresa (uma trava por empresa)


MESES_DE_VENDAS = 13  # mês atual + 12 anteriores: dá para comparar com o mesmo mês do ano passado


def _primeiro_mes(hoje: date) -> date:
    total = hoje.year * 12 + hoje.month - 1 - (MESES_DE_VENDAS - 1)
    return date(total // 12, total % 12 + 1, 1)


def _sincronizar_vendas(empresa: str) -> None:
    """Ranking mensal de vendas. Se falhar, o catálogo já atualizado não é desfeito."""
    hoje = date.today()
    inicio = _primeiro_mes(hoje)
    try:
        linhas = vendas_age.buscar_ranking(empresa, inicio, hoje)
    except Exception as erro:
        print(f"{empresas.NOMES[empresa]}: ranking de vendas não atualizado ({type(erro).__name__}: {erro})")
        return
    # troca todos os meses da janela (mês sem venda alguma também fica limpo)
    meses = [date((inicio.year * 12 + inicio.month - 1 + i) // 12, (inicio.month - 1 + i) % 12 + 1, 1) for i in range(MESES_DE_VENDAS)]
    vendas.gravar(empresa, linhas, meses)
    # por vendedor: separado, para um problema aqui não atrapalhar o ranking de produtos
    try:
        por_vendedor = vendas_age.buscar_vendedores(empresa, inicio, hoje)
        vendas_vendedor.gravar(empresa, por_vendedor, meses)
    except Exception as erro:
        print(f"{empresas.NOMES[empresa]}: ranking de vendedores não atualizado ({type(erro).__name__}: {erro})")
    # por cliente (relatório de quem parou de comprar): também separado
    try:
        por_cliente = vendas_age.buscar_clientes(empresa, inicio, hoje)
        vendas_clientes.gravar(empresa, por_cliente)
    except Exception as erro:
        print(f"{empresas.NOMES[empresa]}: clientes não atualizados ({type(erro).__name__}: {erro})")


def executar(empresa: str = empresas.PADRAO) -> tuple[int, int]:
    """Sincroniza uma empresa. Devolve (total gravado, removidos). Levanta SystemExit com
    mensagem pronta para mostrar quando não dá para continuar."""
    if not empresas.configurada(empresa):
        raise SystemExit(f"{empresas.NOMES[empresa]} ainda não está configurada no computador que atualiza (faltam no .env: {', '.join(empresas.faltando(empresa))}).")
    inicio = datetime.now().replace(microsecond=0)
    repository.criar_tabelas()
    usuarios.criar_tabelas()
    pedidos.criar_tabelas()
    vendas.criar_tabelas()
    vendas_vendedor.criar_tabelas()
    vendas_clientes.criar_tabelas()

    # Trava que vale enquanto esta transação estiver aberta (funciona com o pooler do Supabase).
    with conectar_sistema() as trava:
        if not trava.execute("SELECT pg_try_advisory_xact_lock(%s) AS ok", [_TRAVA + empresas.indice(empresa)]).fetchone()["ok"]:
            raise SystemExit("Já tem uma atualização rodando agora.")

        produtos = age.buscar_produtos(empresa)
        if len(produtos) < MINIMO_ESPERADO:
            raise SystemExit(
                f"Só vieram {len(produtos)} produtos do AGE (esperado >= {MINIMO_ESPERADO}). "
                "Nada foi alterado."
            )
        removidos = repository.gravar_produtos(empresa, produtos)
        _sincronizar_vendas(empresa)
        fim = datetime.now().replace(microsecond=0)
        repository.registrar_sincronizacao(empresa, inicio, fim, len(produtos), removidos)
    return len(produtos), removidos


def main():
    """Rotina diária: sincroniza todas as empresas configuradas nesta máquina.
    Uma empresa com erro não impede as outras; o código de saída avisa que algo falhou."""
    falhou = False
    for empresa in empresas.TODAS:
        if not empresas.configurada(empresa):
            print(f"{empresas.NOMES[empresa]}: pulada (faltam no .env: {', '.join(empresas.faltando(empresa))}).")
            continue
        inicio = datetime.now().replace(microsecond=0)
        try:
            total, removidos = executar(empresa)
        except SystemExit as erro:
            falhou = True
            print(f"{empresas.NOMES[empresa]}: {erro}")
        except Exception as erro:  # um Age fora do ar não pode derrubar a outra empresa
            falhou = True
            print(f"{empresas.NOMES[empresa]}: falhou ({type(erro).__name__}: {erro})")
        else:
            print(f"{empresas.NOMES[empresa]}: {total} produtos gravados, {removidos} removidos "
                  f"({datetime.now().replace(microsecond=0) - inicio}).")
    fechar()
    if falhou:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
