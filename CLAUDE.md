# Catálogo Auto & Auto — API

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
- FastAPI (Python 3.13, `.venv`), pasta `app/`. Front React + Vite vem depois (copiado do repo `catalogo-autoeauto`).
- **Banco do ERP (AGE):** só leitura, schema `dados`. Nada nosso é gravado lá. Ver skill `banco-erp`.
- **Banco do catálogo:** Supabase Postgres. Produtos, categorias, marcas e usuários.
- **Job diário** (Python, roda onde o Age é alcançável, por exemplo 5h): lê a lista de preço 1 + estoque do AGE e atualiza o Supabase. O site só lê o Supabase.
- Hospedagem: Vercel, em `catalogo.autoeauto.com.br`. Fotos no Cloudflare R2, montadas pelo código do produto.
- Toda rota exige login, menos `/saude`.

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
