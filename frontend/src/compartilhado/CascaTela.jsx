import { Container } from "react-bootstrap";
import AjudaPagina from "./AjudaPagina";
import UsuarioTopo from "./UsuarioTopo";

// Moldura comum dos relatórios: cabeçalho com título, link "Todos os relatórios" e barra de filtros.
export default function CascaTela({ titulo, eu, fixa, onMenu, onIr, filtros, subtitulo, ajuda, children }) {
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
              <div className="titulo-linha"><span className="brand-nome">{titulo}</span>{ajuda && <AjudaPagina chave={ajuda} />}</div>
              {subtitulo ? <small className="d-block">{subtitulo}</small>
                : <small className="d-block"><a href="#/relatorios" className="rel-voltar" onClick={(e) => { e.preventDefault(); onIr?.("relatorios"); }}>← Todos os relatórios</a></small>}
            </div>
            {fixa && <div className="ms-auto"><UsuarioTopo eu={eu} /></div>}
          </Container>
        </div>
        {filtros && (
          <div className="barra-filtros">
            <Container fluid style={{ maxWidth: 1280 }}>
              <div className="row g-2 align-items-center">{filtros}</div>
            </Container>
          </div>
        )}
      </div>
      <Container fluid style={{ maxWidth: 1280 }} className="py-3">{children}</Container>
    </div>
  );
}
