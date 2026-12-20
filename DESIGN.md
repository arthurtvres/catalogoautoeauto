# DESIGN.md — Grupo Auto (catálogo interno)

Sistema de design do front (`frontend/src/tema.css`). Formato de 9 seções do projeto awesome-design-md.
Referências de linguagem visual: Stripe (números tabulares, superfícies quase brancas) e Linear (acento único, bordas finas, tabelas densas). A paleta é a do Grupo Auto.

Regra de ouro: **toda cor, raio, sombra e tamanho vem de uma variável `--` do `:root`**. Nada de hex solto nas telas.

## 1. Visual Theme & Atmosphere
- Ferramenta de trabalho: clara, calma e densa. Quem usa fica horas olhando preço, estoque e ranking.
- Superfícies brancas sobre fundo cinza-azulado, separadas por bordas finas (1px), sombras só ao passar o mouse.
- Um único acento: o azul da marca. O vermelho da marca aparece só em logo, avatar e ações destrutivas.
- Números sempre alinhados à direita e tabulares.

## 2. Color Palette & Roles
| Variável | Hex | Papel |
|---|---|---|
| `--marca` | `#0B3F8E` | Acento: botão primário, links, foco, item ativo |
| `--marca-escura` | `#0A3578` | Menu lateral, hover do botão primário |
| `--marca-tinta` | `#123B70` | Cabeçalho das tabelas de relatório, títulos fortes |
| `--vermelho` | `#E31B23` | Marca (avatar), erro, ações destrutivas |
| `--fundo` | `#F4F6FA` | Fundo da página |
| `--superficie` | `#FFFFFF` | Cards, tabelas, cabeçalho, modais |
| `--superficie-2` | `#F7F9FC` | Blocos dentro de cards, cabeçalho de tabela clara |
| `--borda` | `#E1E8F4` | Contorno de cards e divisórias |
| `--borda-forte` | `#D5DDEB` | Contorno de campos e botões neutros |
| `--texto` | `#0F172A` | Texto principal |
| `--texto-2` | `#475569` | Texto secundário |
| `--texto-3` | `#64748B` | Rótulos e apoio (mínimo aceitável sobre branco) |
| `--ok` / `--ok-bg` | `#168653` / `#E3F5EB` | Alta, em estoque |
| `--erro` / `--erro-bg` | `#D14343` / `#FBE7E7` | Queda, estoque zerado, erro |
| `--info` | `#2563EB` | Lucro, links de relatório |

## 3. Typography Rules
- Família: Inter (já carregada no `index.html`), com `system-ui` de reserva.
- Base 15px / 1.5. Escala: 12 (rótulo) · 13 (apoio) · 15 (corpo) · 18 (título de bloco) · 24 (título de tela) · 28 (número de card).
- Pesos: 400 corpo, 500 rótulo, 600 destaque, 700 títulos. Nada de 800 e nada de caixa alta em botões e títulos; só rótulos pequenos de 12px.
- `font-variant-numeric: tabular-nums` em preço, quantidade e relatórios.

## 4. Component Stylings
- **Botão primário**: fundo `--marca`, texto branco, 600, raio 10px. Hover `--marca-escura`. Foco com anel de 3px.
- **Botão neutro/outline**: branco, borda `--borda-forte`, texto `--marca`.
- **Campos**: altura 40px, borda `--borda-forte`, raio 10px; foco com borda `--marca` e anel.
- **Card de produto**: branco, borda `--borda`, raio 12px; hover levanta 2px e borda `--marca`.
- **Tabela de relatório**: cabeçalho `--marca-tinta`, linhas alternadas, top 3 com faixa azul à esquerda, variação em badges.
- **Badge**: pílula, texto 13px/600, fundo suave da cor (`--ok-bg`, `--erro-bg`).
- **Menu lateral**: `--marca-escura`, item ativo com fundo claro translúcido e barra branca de 3px à esquerda.
- **Modal**: sem faixa colorida no topo, raio 14px, sombra média, título 18px/700.

## 5. Layout Principles
- Escala de espaço de 4px: 4, 8, 12, 16, 20, 24, 32.
- Menu lateral fixo de 242px a partir de 992px; conteúdo com 20px de margem lateral.
- Catálogo: 1 coluna no celular, 2 a partir de 576px, 3 a partir de 992px, 4 a partir de 1200px, 5 a partir de 1600px.
- Cards de indicador no topo dos relatórios, em grade que se ajusta à largura.

## 6. Depth & Elevation
- Nível 0: página (`--fundo`). Nível 1: cards e tabelas (borda + `--e-1`). Nível 2: hover e dropdown (`--e-2`). Nível 3: modal (`--e-3`).
- Sombras sempre em azul-acinzentado, nunca preto puro.

## 7. Do's and Don'ts
- Faça: usar variáveis, bordas de 1px, foco visível em tudo que é clicável, números à direita.
- Faça: uma ação primária por tela.
- Não faça: hex solto, mais de um acento, sombra pesada em repouso, caixa alta em botão, `!important` (só para vencer o Bootstrap onde não há outro jeito).
- Não faça: cor como única forma de informar (alta/queda têm seta e sinal, estoque tem número).

## 8. Responsive Behavior
- Breakpoints do Bootstrap: 576 / 768 / 992 / 1200 / 1600.
- Abaixo de 992px o menu vira gaveta aberta pelo botão do cabeçalho.
- Alvos de toque de 40px ou mais. Tabelas largas rolam na horizontal dentro do próprio card.
- `prefers-reduced-motion`: animações reduzidas.

## 9. Agent Prompt Guide
- "Use as variáveis do `:root` de `tema.css`; não crie cor nova sem registrar aqui."
- "Botão primário = `--marca`. Card = branco + borda `--borda` + raio 12px. Número = tabular e à direita."
- "Antes de acabar uma tela: foco visível, contraste do texto mínimo `--texto-3`, nada de caixa alta."
