---
name: banco-erp
description: Banco do ERP antigo da empresa (AGE, PostgreSQL, schema dados) — tabelas e colunas já usadas, regra de título em atraso e cuidados (só leitura). Usar antes de escrever qualquer SQL no banco da empresa.
---

# Banco do ERP (AGE)

- Conexão: `app/core/database.py` -> `conectar()`; variáveis `DB_*` no `.env`.
- **Somente leitura**: a conexão abre com `default_transaction_read_only=on`. Nunca
  gravar aqui; dado nosso vai para o Supabase (`conectar_sistema()`).
- Schema `dados` (search_path `dados, wv, public`). Nomes de coluna com prefixo de tipo:
  `i_` inteiro, `c_` texto, `n_` número, `d_` data, `f_` flag.

## Tabelas e colunas já usadas
| Tabela | Colunas | Usado em |
|---|---|---|
| `dados.titulo` | `i_cdtitulo` (id), `i_cdparceiro` (cliente), `i_cdempresa`, `c_documento`, `d_vencimento`, `d_quitacao` (pago em), `n_vrtitulo`, `n_vracerto`, `f_tpmov` ('C' = a receber), `f_validado`, `f_status` ('C' = cancelado), `i_cdtipotitulo` | `titulos/repository.py` |
| `dados.tipotitulo` | `i_cdtipotitulo`, `c_sigla`, `f_tipo` ('A') | títulos |
| `dados.cliente` | `i_cdparceiro` (**id interno**, liga com título), `i_cdcliente` (**código** que o usuário vê), `c_nome`, `c_nomefantas`, `c_cnpj`, `c_cpf`, `c_endereco`, `c_numend`, `c_bairro`, `c_cep`, `i_cdcidade`, `c_email`, `c_telefone`..`c_telefone4` | `clientes/repository.py`, títulos |
| `dados.cidade` | `i_cdcidade`, `c_nomecidade`, `c_uf` | clientes, empresas |
| `dados.empresa` | `i_cdempresa`, `c_nome`, `c_nomefantasia`, `f_situacao` ('A' = ativa) | `empresas/repository.py` |

**Atenção:** `cliente_id` no sistema = `i_cdparceiro`; `codigo` = `i_cdcliente`.

## Título em atraso (regra única: `titulos/service.py::listar_em_atraso`)
`f_tpmov='C'`, `d_quitacao IS NULL`, `f_validado='S'`, `f_status<>'C'`, `n_vrtitulo>0`,
`tipotitulo.f_tipo='A'`, vencido há pelo menos **dias para cobrar** (config) e no máximo
365 dias. Valor = `n_vrtitulo - COALESCE(n_vracerto,0)`. Clientes isentos saem da lista.
O service troca os 4 telefones pelo melhor celular (`clientes.melhor_whatsapp`) e
padroniza o e-mail. **Outros módulos pegam títulos sempre por esse service.**

## Telefones (`clientes/telefone.py`)
`normalizar_celular()` devolve `55 + DDD + 9 + número` (13 dígitos) ou None. Celular de
10 dígitos sem o 9 ganha o 9. Usado também para o número que a Meta manda.

## Coluna nova
Descobrir antes de usar: `SELECT column_name FROM information_schema.columns WHERE
table_schema='dados' AND table_name='...'` (pela conexão só-leitura). Documentar aqui.
