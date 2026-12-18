---
name: arquitetura-backend
description: Estrutura do backend FastAPI do AT (módulos router/service/repository, os dois bancos, config .env, criação de tabelas, padrão de erros). Usar ao criar módulo, rota, tabela ou configuração nova no backend.
---

# Backend (FastAPI) — `backend/app/`

## Pastas
```
core/config.py         Settings (pydantic-settings) lê o .env. Campo novo -> também no .env.example
core/database.py       conectar()          -> banco do ERP (só leitura)
core/banco_sistema.py  conectar_sistema()  -> Supabase (pool psycopg, commit ao sair do with)
                       criar_tabelas(*esquemas), fechar()
core/formatar.py       moeda(), data_br()
main.py                lifespan cria tabelas; registra routers; CORS
modules/<assunto>/     router.py -> service.py -> repository.py
scripts/               criar_usuario.py, senha_sistema.py, migrar_sqlite.py (já rodado, histórico)
```
Módulos: `titulos`, `clientes` (+ `telefone.py`), `empresas`, `configuracoes`,
`mensagens` (e-mail, WhatsApp, conversas, webhook), `relatorios`, `usuarios`, `sistema`
(tela de usuários com senha própria).

## Regras
- `router` só chama o `service` do próprio módulo. Outro módulo é usado **só pelo
  `service.py` dele** (ex.: `from app.modules.titulos import service as titulos`).
- SQL só no `repository.py`. Placeholders `%s` / `%(nome)s` (psycopg 3). Linhas vêm como
  dict (`dict_row`); `numeric` vem como `float`.
- Banco do ERP: **nunca escrever**. Tudo que é nosso vai para o Supabase.
- Horários: `TIMESTAMP` local sem fuso (`datetime.now().replace(microsecond=0)`).
  Exceção: `envio.entrega_em` é `TIMESTAMPTZ`.

## Tabela nova
1. No `repository.py`: `ESQUEMA = """CREATE TABLE IF NOT EXISTS ...; ALTER TABLE x ENABLE ROW LEVEL SECURITY;"""`
   (RLS sempre ligado; a Data API do Supabase é desligada).
2. Coluna nova em tabela existente: `ALTER TABLE x ADD COLUMN IF NOT EXISTS ...` no fim do ESQUEMA.
3. Acrescentar o ESQUEMA em `criar_tabelas(...)` no `main.py` (ordem importa por FK:
   usuarios antes de mensagens).

## Rota nova
- Router: `APIRouter(prefix="/assunto", tags=[...])`, registrar no loop do `main.py`
  (`dependencies=protegido` = exige login).
- Só admin: `dependencies=[Depends(so_admin)]` (ver skill `login-permissoes`).
- Quem está logado: `request.state.usuario` (`id, nome, email, perfil`).
- Erros: o service levanta exceção própria com mensagem **em português para a tela**
  (ex.: `EnvioRecusado`, `ConversaRecusada`); o router converte em `HTTPException`
  (422 recusa, 404 não achou, 502 serviço externo). O frontend mostra `detail`.
- Rota que chama coisa lenta/bloqueante (urllib): usar `def`, não `async def`.
- Upload: `UploadFile = File(...)` (precisa `python-multipart`, já no requirements).

## Rodar / conferir
- `iniciar.bat` ou `.venv\Scripts\python.exe -m uvicorn app.main:app --reload --reload-dir app`
- Conferir rotas: `curl http://127.0.0.1:8000/openapi.json`. `/docs` aberto (desligar em produção).
- Scripts avulsos: `./.venv/Scripts/python -c "..."`; chamar `fechar()` no fim (pool).
- Pacote novo: instalar no .venv **e** acrescentar em `requirements.txt` (ordem alfabética, versão fixa).
