# Catálogo Auto & Auto

Catálogo interno (vendedores e compradores, não é para cliente final) da Auto e Auto Peças.
Mostra produto, descrição, código interno, código do produto, preço (lista de preço 1) e estoque.
Preço e estoque atualizam **uma vez por dia**. Exige login.

## Como trabalhar com o Arthur
- **Sempre responder em português.** Respostas curtas e diretas.
- Passo a passo, pedindo aprovação nas decisões.
- **Commit quem faz é ele.** Eu só passo o texto, em inglês, no formato `feat: ...`.
- Nunca ler nem mostrar segredos do `.env` (tokens, senhas, chaves).
- Nomes de código, comentários e textos em português, simples.

## Stack e decisões
- Duas pastas: `backend/` (FastAPI, Python 3.13, `backend/.venv`, código em `backend/app/`, `.env` em `backend/.env`) e `frontend/` (React + Vite + react-bootstrap).
- Rodar a API: dentro de `backend/`, `.venv\Scripts\python.exe -m uvicorn app.main:app --reload`. Front: dentro de `frontend/`, `npm run dev`.
- **Banco do ERP (AGE):** só leitura, schema `dados`. Nada nosso é gravado lá. Ver skill `banco-erp`.
- **Banco do catálogo:** Supabase Postgres. Produtos, categorias, marcas e usuários.
- **Job diário** (Python, roda onde o Age é alcançável, por exemplo 5h): lê a lista de preço 1 + estoque do AGE e atualiza o Supabase. O site só lê o Supabase.
- Hospedagem: Vercel, em `catalogo.autoeauto.com.br`. Fotos no Cloudflare R2, montadas pelo código do produto.
- Toda rota exige login, menos `/saude`. Login = Supabase Auth (e-mail + senha); o token (JWT) é conferido na API.
- Hospedagem: dois projetos na Vercel a partir do mesmo repo (Root Directory `backend` e `frontend`).

## Permissões (tabela `perfil` no Supabase: `user_id, nome, email, papel, ativo`)
| Papel | Pode |
|---|---|
| `admin` (Arthur) | tudo; cadastra comprador e vendedor; muda o tipo dos outros |
| `comprador` | cadastra/desativa vendedor e troca senha dele; edita produto (nome, aplicação, marca, ref. montadora) e foto; vê data e valor da última compra |
| `vendedor` | só consulta |
- Quem tem login mas não tem linha ativa em `perfil` recebe 403. Admin só se cria direto no banco (INSERT em `perfil`).
- Backend: `modules/usuarios/acesso.py` (`perfil_logado`, `so_gestor`, `so_admin`); regra de quem mexe em quem em `modules/usuarios/service.py`. Rota nova de edição = `Depends(so_gestor)` **e** esconder o botão no front (`ehGestor(eu)`).
- Edição de produto grava na própria linha e marca o campo em `produto.edicoes`; a sincronização diária **não sobrescreve** campo editado (CASE no UPSERT em `produtos/repository.py`). Preço, estoque e códigos nunca são editáveis.
- Foto enviada: convertida para JPEG (máx. 1200 px) e guardada no bucket público `produtos` do Supabase Storage; `produto.foto_url` aponta para ela. Sem `foto_url`, vale a foto do R2 pelo código do produto.
- Cadastro de usuário e upload de foto usam a chave **secret** do Supabase (`SUPABASE_SECRET_KEY`, só no `.env` do backend e na Vercel; nunca no front nem no GitHub).

## Skills (`.claude/skills/`)
Copiadas do projeto de cobrança (`modulo-cobranca`). Falam do AT, então adaptar ao catálogo
quando algo divergir (pastas, módulos, perfis).

| Skill | Quando usar |
|---|---|
| `arquitetura-backend` | criar módulo/rota/tabela, config `.env`, bancos, erros |
| `banco-erp` | qualquer SQL no banco do AGE |
| `login-permissoes` | login, sessão, usuários, perfis |
| `testar-no-navegador` | como testar telas e rotas |
| `i-have-adhd` | `/i-have-adhd` liga o estilo de resposta objetivo (ação primeiro, passos numerados) |

Ao terminar uma feature, atualizar a skill do assunto.

**Última compra** (data + valor unitário da nota de entrada mais recente, vinda do Age pela sincronização): só `comprador` e `admin`. A API devolve `ultima_compra: null` para vendedor (filtrado em `produtos/service.py::_pode_ver_compra`, nunca só no front). Nunca expor custo/compra para vendedor.

## Sincronização diária (Age → Supabase)
Roda numa máquina Windows que enxerga o Age, pelo Agendador de Tarefas: `backend\scripts\agendar_sincronizacao.ps1` (cria a tarefa, padrão 06:30; se o PC estava desligado, roda ao ligar). A tarefa chama `scripts\sincronizar_diario.ps1`: 3 tentativas (5 min entre elas) e log em `backend\logs\sincronizacao.log`. Se falhar, o catálogo fica com os dados do dia anterior (a gravação é uma transação). O `.env` dessa máquina aponta para o Age de produção.

**Botão "Atualizar agora"** (qualquer usuário ativo, inclusive vendedor): a API só grava um pedido em `sincronizacao_pedido` (um por vez; 5 min de intervalo entre atualizações). Quem sincroniza é a máquina da empresa: a tarefa do Windows roda `app.scripts.atender_pedidos` a cada minuto (criada por `agendar_sincronizacao.ps1`, log em `backend\logs\pedidos.log`). Pedido sem resposta em 10 min vira erro. A tarefa diária e o botão nunca rodam juntos (trava no banco). Front: `lib/useSincronizacao.js` + bloco "Atualizar agora" no `Sidebar`.

## Várias empresas (Auto e Auto + AutoLeve)
Mesmo Supabase, mesma API: `produto` tem a coluna `empresa` (`autoeauto` | `autoleve`) e a chave é `(empresa, id)`, porque o código do Age se repete. Cada empresa tem o seu Age (AutoLeve em outro servidor: variáveis `LEVE_DB_*` no `.env` do computador que sincroniza). Registro das empresas: `backend/app/core/empresas.py`.
- O front manda o cabeçalho `X-Empresa` em toda chamada; sem ele vale `autoeauto`. A API valida na dependência `empresa_atual` (`usuarios/acesso.py`): empresa inválida = 400, sem acesso = 403. **Toda consulta de produto filtra por empresa.**
- Acesso por usuário: `perfil.empresas` (padrão só Auto e Auto); admin vê todas. Só o admin libera empresa (tela de Usuários).
- A escolha da empresa é por navegador (localStorage), então cada pessoa/máquina vê a sua sem mexer nas outras.
- Sincronização: a rotina diária faz todas as empresas configuradas (a que falha não derruba a outra); o botão "Atualizar agora" pede para a empresa que está na tela. Uma trava e um pedido ativo por empresa.
- Suposição ainda não conferida: AutoLeve usa as mesmas listas de preço (1 e 2) e locais de estoque (1 e 2) do Auto e Auto, e as lojas aparecem com os nomes Imperatriz/Marabá.

