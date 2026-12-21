import { Container } from "react-bootstrap";
import AjudaPagina from "../../compartilhado/AjudaPagina";
import UsuarioTopo from "../../compartilhado/UsuarioTopo";
import Relatorios from "./RelatorioProdutos";
import RelatorioVendedores from "./RelatorioVendedores";
import RelatorioEstoqueParado from "./RelatorioEstoqueParado";
import RelatorioRuptura from "./RelatorioRuptura";
import RelatorioClientes from "./RelatorioClientes";
import { pode } from "../../lib/formatar";

// Lista de relatórios. Relatório novo = uma linha aqui + a tela dele.
const RELATORIOS = [
  { id: "produtos", permissao: "relatorio_produtos", titulo: "Ranking de produtos", texto: "Os produtos que mais venderam no mês, com lucro e comparação com o mês anterior.", Tela: Relatorios },
  { id: "vendedores", permissao: "relatorio_vendedores", titulo: "Ranking de vendedores", texto: "Quem mais vendeu e lucrou no mês, com ticket médio e comparação com o mês anterior.", Tela: RelatorioVendedores },
  { id: "estoque-parado", permissao: "relatorio_estoque_parado", titulo: "Estoque parado", texto: "Produtos com estoque que não vendem há meses e quanto dinheiro está preso neles.", Tela: RelatorioEstoqueParado },
  { id: "ruptura", permissao: "relatorio_ruptura", titulo: "Ruptura de estoque", texto: "Produtos que vendem bem e estão zerados ou com estoque para poucos dias.", Tela: RelatorioRuptura },
  { id: "clientes", permissao: "relatorio_clientes", titulo: "Clientes que pararam de comprar", texto: "Quem comprava e sumiu há 30, 60 ou 90 dias, dos que mais compravam para os que menos.", Tela: RelatorioClientes },
];

export default function RelatoriosHub({ subtela, onIr, ...resto }) {
  const liberados = RELATORIOS.filter((r) => pode(resto.eu, r.permissao));
  const aberto = liberados.find((r) => r.id === subtela);
  if (aberto) return <aberto.Tela {...resto} onIr={onIr} />;

  const { eu, fixa, onMenu } = resto;
  return (
    <div className="app">
      <div className="header-sticky">
        <div className="rel-cabecalho">
          <Container fluid style={{ maxWidth: 1280 }} className="d-flex align-items-center gap-3 flex-wrap">
            {!fixa && (
              <button type="button" className="btn-menu" onClick={onMenu} aria-label="Abrir menu" title="Menu">
                <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
                  <path d="M4 7h16M4 12h16M4 17h16" />
                </svg>
              </button>
            )}
            <div>
              <div className="titulo-linha"><span className="brand-nome">Relatórios</span><AjudaPagina chave="relatorios" /></div>
              <small className="d-block">Escolha o relatório que quer abrir</small>
            </div>
            {fixa && <div className="ms-auto"><UsuarioTopo eu={eu} /></div>}
          </Container>
        </div>
      </div>
      <Container fluid style={{ maxWidth: 1280 }} className="py-4">
        <div className="rel-lista">
          {liberados.map((r) => (
            <a key={r.id} href={`#/relatorios/${r.id}`} className="rel-item" onClick={(e) => { e.preventDefault(); onIr(`relatorios/${r.id}`); }}>
              <span className="rel-item-titulo">{r.titulo}</span>
              <span className="rel-item-texto">{r.texto}</span>
              <span className="rel-item-abrir">Abrir ›</span>
            </a>
          ))}
        </div>
      </Container>
    </div>
  );
}
