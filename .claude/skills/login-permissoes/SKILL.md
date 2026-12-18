---
name: login-permissoes
description: Login (e-mail + senha bcrypt, sessão JWT em cookie), usuários, perfis admin/supervisor/operador e a tela Sistema (cadastro de usuários protegido por senha própria). Usar ao mexer em login, usuários, perfis, restringir rota/tela ou na tela Sistema.
---

# Login e permissões

## Arquivos
- `backend/app/modules/usuarios/` — `repository.py` (tabela `usuario`), `service.py`, `router.py` (`/auth`)
- `backend/app/scripts/criar_usuario.py` — cadastro pelo terminal
- `frontend/src/app/login/` — `TelaLogin.jsx`, `useSessao.js`, `api.js`
- `frontend/src/app/modulos.jsx` — `modulosDoUsuario()`; `AppShell.jsx` aplica

## Como funciona
- Tabela `usuario` no Supabase: `nome, email (único, minúsculo), senha_hash (bcrypt),
  ativo, perfil, ultimo_acesso, tentativas_erradas, travado_ate`.
- `POST /auth/login` -> cookie httpOnly `sessao` (JWT HS256 com `SESSAO_CHAVE`, 8h,
  SameSite=lax; `SESSAO_COOKIE_SEGURO=true` em produção com HTTPS).
- 5 senhas erradas -> trava 5 min. E-mail inexistente gasta o mesmo tempo (hash falso).
- Senha: mínimo 8, máximo 72 bytes (limite do bcrypt).
- `usuario_logado` (dependência) protege todas as rotas e põe `request.state.usuario`
  = `{id, nome, email, perfil}`. `GET /auth/eu` devolve isso para a tela.

## Perfis
| Perfil | Vê |
|---|---|
| `admin` | tudo, inclusive a tela Sistema (Arthur) |
| `supervisor` | tudo menos a tela Sistema: Métricas, histórico e muda Configuração (Eleide, a mãe) |
| `operador` (padrão) | Cobrança > Títulos (consultar e enviar) e Mensagens |

- **Backend** (`usuarios/router.py`, 403 com mensagem):
  - `so_gestor` (admin ou supervisor): `PUT/POST/DELETE /configuracoes/*`,
    `GET /mensagens/metricas`, `GET /mensagens/envios`.
  - `so_admin` (só admin): router inteiro `/sistema`.
  - Perfil novo: `PERFIS` no service + o CHECK `usuario_perfil_check` no ESQUEMA do repository.
  Leituras usadas pela tela de Títulos (`GET /configuracoes/dias-para-cobrar`,
  `/mensagens/ultimos-envios`) ficam livres.
- **Tela:** item de `MODULOS` ou de `secoes` com `perfis: [...]` some para quem não
  tem o perfil. Hoje: seções `metricas` e `configuracao` (`admin`, `supervisor`) e módulo `sistema` (`admin`).
- Restringir algo novo = **as duas coisas**: `perfis` na tela + `so_gestor`/`so_admin` na rota.

## Tela Sistema (cadastro de usuários) — só admin + senha própria
- Menu "Sistema" (`perfis: ["admin"]`). Ao abrir, pede a **senha da tela** (não é a de login).
  Libera por 30 min (cookie httpOnly `sistema_liberado`, JWT com `escopo: "sistema"` e `sub`
  = id do usuário). Sair da tela ou "Travar" chama `/sistema/bloquear`.
- Senha da tela: hash bcrypt em `configuracao.senha_sistema_hash`. Criada da primeira vez **na
  própria tela** (`POST /sistema/criar-senha`, form `CriarSenha.jsx`): só se ainda não existe
  (senão 403) e confirmando a senha de LOGIN do admin; já libera a tela. Também dá pelo terminal
  (`python -m app.scripts.senha_sistema`). Troca na tela exige a atual. 5 erros = trava 10 min (contador na memória).
- Backend `modules/sistema/` (service + router `/sistema`, router inteiro com `so_admin`):
  `GET /estado`, `POST /desbloquear`, `POST /bloquear`; com liberação (senão **423**):
  `GET/POST /usuarios`, `PUT /usuarios/{id}` `{perfil?, ativo?}`, `PUT /usuarios/{id}/senha`,
  `PUT /senha` `{atual, nova}`. Ninguém tira o próprio admin nem se desativa (403).
- Front `modules/sistema/`: `SistemaPage` (estado, trava ao desmontar), `Desbloqueio`,
  `Usuarios` (tabela + `NovoUsuario`), `SenhaDaTela`, `CampoSenha`.
- Desativar usuário derruba o acesso na hora (`usuario_do_token` confere `ativo`); perfil
  novo também vale no próximo clique.

## Comandos (dentro de `backend/`)
```
.\.venv\Scripts\python.exe -m app.scripts.criar_usuario            # novo (pede perfil)
.\.venv\Scripts\python.exe -m app.scripts.criar_usuario --senha    # trocar senha
.\.venv\Scripts\python.exe -m app.scripts.criar_usuario --perfil   # trocar perfil
.\.venv\Scripts\python.exe -m app.scripts.criar_usuario --lista    # listar
.\.venv\Scripts\python.exe -m app.scripts.senha_sistema            # criar/trocar a senha da tela Sistema
```
O Arthur cria os usuários ele mesmo (a senha é digitada escondida). Usuário de teste: skill
`testar-no-navegador`.
