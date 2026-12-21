# MAPA DO BACK-END

Leia este arquivo ANTES de mexer no back-end. Ache aqui o arquivo certo, abra só ele (e os vizinhos que ele chama) e não varra a pasta inteira. Depois de mudar algo, atualize a linha correspondente aqui.

Stack: FastAPI (Python 3.13) + Postgres do Supabase (catálogo) + Postgres do Age (ERP, só leitura) + Supabase Auth/Storage. Deploy na Vercel (`app/main.py`).

## Regras que valem em tudo
- **Custo:** `produto.ultima_compra_valor` vem de `n_precocusto` do Age (o "Prc.Custo Últ.Compra" da tela); sem ele, valor da última nota de entrada. A data da última compra continua da nota.
- **Brinde:** produto com `f_brinde='S'` no Age vira `produto.brinde` e fica fora do ranking de produtos, estoque parado, ruptura e alertas (o catálogo continua mostrando). Todo SQL novo de relatório/alerta sobre `produto` deve ter `NOT brinde`.
- **Camadas por módulo:** `router.py` (rotas, só recebe e devolve) → `service.py` (regra de negócio, permissões) → `repository.py` (SQL no Supabase) / `age.py` (SQL no Age). Rota nunca tem SQL; repository nunca decide permissão.
- **Empresa:** toda rota de dados usa `Depends(empresa_atual)` (cabeçalho `X-Empresa`; padrão `autoeauto`). Toda tabela de dados tem a coluna `empresa`. Empresas e conexões: `core/empresas.py`.
- **Age é só leitura** (`default_transaction_read_only=on`): só `SELECT`, sem tabela temporária. Período de relatório sempre com `DI` e `DF`.
- **Quem pode o quê:** `perfil.papel` (admin, geral, comprador, vendedor) + `perfil.permissoes` (lista efetiva). A rota exige com `exige_permissao("chave")`; o service mascara campos (valor, lucro, custo) quando falta permissão. Catálogo das 10 permissões e padrões: `usuarios/permissoes.py`.
- **Erro de negócio:** `raise Recusado(status, "mensagem")` (`core/erros.py`); o `main.py` transforma em resposta JSON.
- **Segredos:** só no `.env` / variáveis da Vercel. Nunca em arquivo versionado.
- **Nome interno `papel`** = "função" na tela.

## core/ (infra compartilhada)
| Arquivo | Faz |
|---|---|
| `config.py` | `Settings` lê o `.env` (URLs, chaves, Age de cada empresa). |
| `empresas.py` | Registro das empresas (`autoeauto`, `autoleve`): `valida`, `params_age`, `configurada` (esta máquina alcança o Age?), `faltando`, `fotos_base_url`, `tem_maraba`. |
| `database.py` | `conectar(empresa)`: conexão de leitura no Age da empresa. |
| `banco_sistema.py` | `conectar_sistema()`: conexão (pool) com o Supabase; faz commit ao sair do `with`, rollback no erro. |
| `seguranca.py` | `usuario_logado`: valida o JWT (JWKS do Supabase); 401 se inválido. |
| `supabase_api.py` | Chamadas à API do Supabase: criar/apagar/banir usuário, trocar senha, enviar/apagar foto no Storage. |
| `erros.py` | `Recusado`. |
| `exportar.py` | Gera Excel (openpyxl) e PDF (reportlab) de qualquer relatório: `gerar(formato, titulo, cabecalho, colunas, linhas)` com `Coluna(titulo, chave, tipo, largura, pdf)`. Só formata; quem chama decide quais colunas entram (permissões). |
| `main.py` (em `app/`) | Cria o app, CORS, tratadores de erro, `/saude`, registra os routers. |

## modules/usuarios/ (login, funções, permissões)
| Arquivo | Faz |
|---|---|
| `acesso.py` | `perfil_logado` (token válido + usuário ativo, com permissões efetivas), `exige_permissao`, `tem`, `so_admin`, `gere_usuarios`, `empresa_atual`, cache (`esquecer`). **Dependências de todas as rotas.** |
| `permissoes.py` | Catálogo (10 chaves, inclui `relatorio_estoque_parado`, `relatorio_ruptura` e `relatorio_clientes`), padrão por função, `efetivas`, `validar`. |
| `service.py` | Regras de quem cria/gerencia quem (`CRIA`, `_pode_gerir`, `_empresas`), criar/atualizar/trocar senha, `definir_permissoes` (só admin). |
| `repository.py` | Tabela `perfil` (SQL): buscar, listar, inserir, atualizar, `definir_permissoes`. |
| `router.py` | `GET /eu`, `GET/POST /usuarios`, `PATCH /usuarios/{id}`, `PUT /usuarios/{id}/senha`, `PUT /usuarios/{id}/permissoes`, `GET /permissoes`. |
| `schemas.py` | Modelos de entrada e saída. |

## modules/produtos/ (catálogo)
| Arquivo | Faz |
|---|---|
| `age.py` | `buscar_produtos(empresa)`: lê produtos, preço e estoque no Age (usado só na sincronização). |
| `repository.py` | Tabela `produto` (PK `empresa,id`): `gravar_produtos`, `registrar_sincronizacao`, `atualizar_produto` (edição manual, a sincronização respeita), foto. |
| `consultas.py` | Leitura do catálogo: `listar` (busca por relevância, filtros, ordem), `buscar_por_id`, `categorias`, `marcas`, `contar_veiculos`, `contagem_estoque`, `ultima_sincronizacao`. |
| `veiculos.py` | Montadoras: expressões regulares para o filtro de veículo. |
| `imagem.py` | `preparar`: valida e converte a foto enviada para JPEG. |
| `service.py` | Monta a resposta (`_produto`), esconde custo/última compra sem `ver_custo`, editar produto e foto (`editar_produto`, `enviar_foto`, `remover_foto`). |
| `router.py` | `GET /produtos`, `GET /produtos/{id}`, `PATCH /produtos/{id}`, `POST/DELETE /produtos/{id}/foto`, `GET /categorias`, `/marcas`, `/veiculos`, `/atualizacao`. Edição exige `editar_produtos`. |
| `schemas.py` | `Produto`, `Loja`, `UltimaCompra`, `EdicaoProduto` etc. |

## modules/relatorios/
| Arquivo | Faz |
|---|---|
| `age.py` | SQL no Age: `buscar_ranking` (por produto/mês) e `buscar_vendedores` (por vendedor/mês). Só vendas faturadas (`f_faturou='S'`). |
| `repository.py` | Tabela `ranking_mensal` (produtos): `gravar`, `meses`, `ranking` (ordem por quantidade/valor/lucro/variação), `totais`. |
| `vendedores_repository.py` | Tabela `ranking_vendedor_mensal`: `gravar`, `meses`, `ranking`. |
| `service.py` / `vendedores_service.py` | Calculam variação contra o mês anterior, escondem valor/lucro/totais sem permissão e recusam ordenar por coluna escondida. |
| `router.py` | `GET /relatorios/meses`, `/ranking`, `/ranking/exportar`, `/vendedores/meses`, `/vendedores/ranking`, `/vendedores/ranking/exportar` (`?formato=xlsx|pdf`), `/estoque-parado` (+`/exportar`), `/ruptura` (+`/exportar`), `/clientes` (+`/exportar`). Exigem `relatorio_produtos` / `relatorio_vendedores` / `relatorio_estoque_parado` / `relatorio_ruptura` / `relatorio_clientes`. |
| `estoque_repository.py` | SQL do estoque parado (`parados`, `totais_parados`: estoque>0 sem venda desde o mês de corte e sem compra recente; valor = estoque × custo da última compra) e da ruptura (`ruptura`, `totais_ruptura`, `meses_base_ruptura`: giro dos 3 últimos meses fechados, ≥2 meses com venda e média ≥1; disponível = estoque − reservado por loja; cobertura em dias). Só lê tabelas do catálogo (`produto`, `ranking_mensal`). |
| `estoque_service.py` | `parados(janela 3/6/12)` e `ruptura(dias 7/15/30, situação)`: validam parâmetros (422), checam permissão de ordenar por custo/venda (403), 404 sem vendas carregadas, mascaram custo/valor/venda sem `ver_custo`/`ver_faturamento`. |
| `clientes_repository.py` | Tabela `cliente_resumo` (um resumo por cliente, janela de 13 meses; criada pela sincronização): `gravar` (troca o da empresa), `tem_dados`, `desde`, `parados` (última compra ≤ corte e pedidos ≥ mínimo), `totais`. Ordens em lista fechada. |
| `clientes_service.py` | `parados(dias 30/60/90, pedidos_min 1/2/3/5)`: 422 se inválido, 403 ao ordenar por valor sem `ver_faturamento`, 404 antes da 1ª sincronização; nome = fantasia > nome > "Cliente N"; valor e ticket só com `ver_faturamento`. |
| `age.py` | Também `buscar_clientes(empresa, di, df)`: resumo por cliente (`dados.cliente` + pedidos faturados). Só SELECT. |
| `exportacao.py` | Exportar Excel/PDF: `produtos(...)`, `vendedores(...)`, `parados(...)` e `ruptura(...)` reaproveitam o service da tela (mesmas permissões) e montam as colunas; coluna sem permissão não entra no arquivo. |
| `schemas.py` | `ItemRanking`, `Totais` (campos opcionais), `ItemVendedor`, `Meses`. |

## modules/painel/ (tela inicial "Painel")
| Arquivo | Faz |
|---|---|
| `service.py` | `resumo(empresa, perfil)`: junta `vendas` (faturamento/lucro do mês vs. anterior, exige `ver_totais`), `produtos`, `vendedores` (top 5), `estoque_parado` e `ruptura` (totais + 5 primeiros). Bloco sem a permissão do relatório não vem; bloco sem dados vira `None`. Reaproveita os services dos relatórios (mesma máscara). |
| `router.py` | `GET /painel` (qualquer logado; o conteúdo depende das permissões). |

## modules/alertas/ (tela "Alertas" e número no menu)
| Arquivo | Faz |
|---|---|
| `repository.py` | SQL em `produto`: `sem_preco` (estoque>0 e preço zerado na loja) e `sem_custo` (estoque>0 e sem `ultima_compra_valor`). |
| `service.py` | `resumo(empresa, perfil, limite)`: blocos por permissão: `ruptura` (`relatorio_ruptura`, 15 dias, via `estoque_service.ruptura`), `sem_preco` (`editar_produtos`), `sem_custo` (`ver_custo`) + `total`. |
| `router.py` | `GET /alertas?limite=` (lista) e `GET /alertas/total` (número do menu). O painel também traz `alertas.total`. |

## modules/sincronizacao/ (botão "Atualizar preço e estoque")
| Arquivo | Faz |
|---|---|
| `repository.py` | Tabela `sincronizacao_pedido`: `criar`, `reivindicar` (a máquina da empresa pega o pedido), `concluir`, `ultimo`, `expirar_travados`. |
| `service.py` / `router.py` | `GET/POST /sincronizacao` (o botão só cria o pedido; quem executa é a máquina da empresa). |

## scripts/ (rodam na máquina da empresa, que alcança o Age)
| Script | Faz |
|---|---|
| `sincronizar.py` | `executar(empresa)`: lê o Age e grava produtos; depois `_sincronizar_vendas` (ranking de produtos e de vendedores, 13 meses). `main()` percorre as empresas configuradas. Rotina diária 06:30. |
| `atender_pedidos.py` | Fica verificando pedidos do botão e chama `sincronizar.executar`. |
| `conferir_*.py`, `explorar_age.py`, `testar_consulta_age.py` | Ferramentas de conferência e exploração do Age; não fazem parte do app. |

## Onde mexer quando o pedido for...
- **Nova permissão:** `usuarios/permissoes.py` (+ padrão por função) → rota com `exige_permissao` → service mascara o campo → front `pode(eu, chave)`.
- **Novo relatório:** SQL em `relatorios/age.py` → tabela e gravação em um `*_repository.py` → ler em `sincronizar._sincronizar_vendas` → service + rota + schema → **exportação:** função em `relatorios/exportacao.py` + rota `/exportar` + `api.exportarX` e `<BotaoExportar>` no front.
- **Campo novo no produto:** `produtos/age.py` (origem) → `repository.py` (coluna e gravação) → `schemas.py` → `service._produto`.
- **Nova empresa:** `core/empresas.py` + `.env` + cabeçalho `X-Empresa` no front. Todas as tabelas já têm `empresa`.
- **Regra de quem cria quem:** `usuarios/service.py` (`CRIA`, `_pode_gerir`).
