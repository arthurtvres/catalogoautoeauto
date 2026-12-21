// Textos curtos do "?" de cada tela: o que a tela oferece, em poucas linhas.
export const AJUDA = {
  catalogo: {
    titulo: "Catálogo",
    itens: [
      "Busque pelo nome ou código do produto na barra de busca.",
      "Filtre por categoria, montadora e “Só com estoque”; ordene por nome ou preço.",
      "Cada cartão mostra preço e estoque por loja. Clique para ver os detalhes.",
      "Quem tem permissão edita nome, aplicação, marca e foto no detalhe.",
      "Custo e última compra só aparecem para quem tem permissão.",
    ],
  },
  painel: {
    titulo: "Painel",
    itens: [
      "Resumo do mês: faturamento e lucro contra o mês anterior.",
      "Clique em um cartão para abrir o relatório de onde vem o número.",
      "Abaixo, os 5 primeiros de cada lista: produtos, vendedores, ruptura e estoque parado.",
      "Você só vê o que as suas permissões liberam.",
    ],
  },
  alertas: {
    titulo: "Alertas",
    itens: [
      "Ruptura: produtos que vendem todo mês e estão zerados ou duram até 15 dias.",
      "Sem preço: tem estoque, mas o preço está zerado numa loja.",
      "Sem custo: tem estoque, mas não há custo de compra, e o lucro fica errado.",
      "Clique em um produto para abrir os detalhes.",
    ],
  },
  relatorios: {
    titulo: "Relatórios",
    itens: [
      "Escolha o relatório que quer abrir.",
      "Só aparecem os relatórios liberados para você.",
      "Todos podem ser exportados em Excel ou PDF.",
    ],
  },
  produtos: {
    titulo: "Ranking de produtos",
    itens: [
      "Os produtos que mais venderam no mês; troque o mês no filtro.",
      "Clique no título de uma coluna para ordenar.",
      "A variação compara com o mês anterior.",
      "Exporte em Excel ou PDF.",
      "Passe o mouse nos títulos para ver como cada número é calculado.",
    ],
  },
  vendedores: {
    titulo: "Ranking de vendedores",
    itens: [
      "Quem mais vendeu no mês; troque o mês no filtro.",
      "Mostra pedidos, vendido, lucro e ticket médio, conforme a sua permissão.",
      "Clique no título de uma coluna para ordenar.",
      "Exporte em Excel ou PDF.",
    ],
  },
  "estoque-parado": {
    titulo: "Estoque parado",
    itens: [
      "Produtos com estoque que não venderam no período (3, 6 ou 12 meses).",
      "Produto comprado dentro do período não entra, porque é novo.",
      "O valor parado é o estoque × o custo da última compra.",
      "Filtre por nome ou código, ordene pelas colunas e exporte em Excel ou PDF.",
    ],
  },
  clientes: {
    titulo: "Clientes que pararam de comprar",
    itens: [
      "Clientes que compravam e estão há 30, 60 ou 90 dias sem comprar.",
      "Os de maior valor aparecem primeiro: são os que mais vale ligar.",
      "“Pelo menos X pedidos” tira quem comprou só uma vez, por acaso.",
      "Olha os últimos 12 meses. Exporte a lista em Excel ou PDF.",
    ],
  },
  ruptura: {
    titulo: "Ruptura de estoque",
    itens: [
      "Produtos que vendem todo mês e estão zerados ou com estoque curto.",
      "Disponível = estoque − reservado. “Dura (dias)” = quanto tempo o estoque aguenta no ritmo de venda.",
      "Escolha 7, 15 ou 30 dias para definir o que é estoque baixo.",
      "Exporte em Excel ou PDF.",
    ],
  },
  usuarios: {
    titulo: "Usuários",
    itens: [
      "Cadastre quem acessa o catálogo e defina a função de cada um.",
      "O admin clica no nome da pessoa para ajustar as permissões dela.",
      "Você pode desativar um usuário sem apagar o histórico.",
    ],
  },
};
