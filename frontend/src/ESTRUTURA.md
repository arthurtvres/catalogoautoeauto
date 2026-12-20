# Estrutura do front-end

- `main.jsx`, `App.jsx`, `tema.css`: entrada, login/empresa e estilos (tokens do `DESIGN.md`).
- `layout/`: moldura do sistema (`Shell` = rotas por hash, `Sidebar` = menu).
- `telas/<tela>/`: uma pasta por tela, com tudo que só ela usa.
  - `catalogo/`: Catalogo, ProdutoCard, ProdutoModal, Foto, Loja, SearchBar
  - `painel/`: Painel
  - `alertas/`: Alertas
  - `relatorios/`: RelatoriosHub (lista) + um arquivo por relatório
  - `usuarios/`: Usuarios, PermissoesModal
  - `login/`: Login
- `compartilhado/`: peças usadas por mais de uma tela (Dica, AjudaPagina, CascaTela, TituloOrdenavel, BotaoExportar, BotaoAtualizar, UsuarioTopo, ErroTela, AcessoNegado).
- `lib/`: lógica sem tela (`api.js`, `formatar.js`, `ajuda.js`, hooks).

Regra: peça usada por uma tela só fica na pasta dela; passou a ser usada por duas, vai para `compartilhado/`.
Tela nova = pasta em `telas/` + entrada em `layout/Shell.jsx` (PAGINAS) + item em `layout/Sidebar.jsx` + texto do "?" em `lib/ajuda.js`.
