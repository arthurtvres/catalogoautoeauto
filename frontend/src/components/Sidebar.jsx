import { Badge, Button, Offcanvas } from "react-bootstrap";
import { IconeAtualizar, textoAtualizar } from "./BotaoAtualizar";
import { supabase } from "../lib/supabase";
import { EMPRESA, PAPEL, ehGestor } from "../lib/formatar";

const Icone = ({ children }) => (
  <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{children}</svg>
);

function Item({ icone, children, onClick }) {
  return (
    <button type="button" className="sidebar-item" onClick={onClick}>
      {icone}
      <span>{children}</span>
    </button>
  );
}

// Menu lateral: quem está logado, atalhos (só o que o papel permite) e Sair.
// Para adicionar uma tela nova: um <Item> aqui (e `ehGestor(eu)` se for só comprador/admin).
function Atualizar({ sync }) {
  const { estado, erro, pedindo, ativo, pedir } = sync;
  const travado = ativo || pedindo || (estado?.espera_segundos ?? 0) > 0;
  const aviso = erro || estado?.status === "erro";
  const texto = textoAtualizar(sync);
  return (
    <div className="px-3 pb-3">
      <Button variant="outline-light" className="w-100 d-flex align-items-center justify-content-center gap-2"
        disabled={travado} onClick={pedir}>
        <IconeAtualizar girando={ativo || pedindo} tamanho={18} />
        Atualizar agora
      </Button>
      <div className={`small mt-2 ${aviso ? "text-warning" : "sidebar-email"}`} role="status">
        {texto === "Atualizar preço, estoque e última compra agora" ? "Busca preço, estoque e última compra no sistema agora." : texto}
      </div>
    </div>
  );
}

export default function Sidebar({ sync, empresa, onTrocarEmpresa, eu, aberto, onFechar, onUsuarios }) {
  const inicial = (eu.nome || eu.email || "?").trim().charAt(0).toUpperCase();

  return (
    <Offcanvas show={aberto} onHide={onFechar} placement="end" className="sidebar-marca" aria-label="Menu">
      <Offcanvas.Header closeButton closeVariant="white">
        <Offcanvas.Title as="span" className="brand-nome fs-6">Menu</Offcanvas.Title>
      </Offcanvas.Header>

      <Offcanvas.Body className="d-flex flex-column p-0">
        <div className="sidebar-quem">
          <div className="sidebar-avatar" aria-hidden="true">{inicial}</div>
          <div className="min-w-0">
            <div className="fw-semibold text-truncate">{eu.nome}</div>
            <div className="small text-truncate sidebar-email" title={eu.email}>{eu.email}</div>
            <Badge bg="light" text="dark" className="mt-1 fw-semibold">{PAPEL[eu.papel]}</Badge>
          </div>
        </div>

        <nav className="sidebar-menu">
          <Item
            onClick={onFechar}
            icone={<Icone><path d="M3 9l7-6 7 6v8a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9z" /><path d="M8 18v-6h4v6" /></Icone>}
          >
            Catálogo
          </Item>
          {ehGestor(eu) && (
            <Item
              onClick={() => { onFechar(); onUsuarios(); }}
              icone={<Icone><circle cx="8" cy="7" r="3" /><path d="M2 17c0-3 2.7-5 6-5s6 2 6 5" /><path d="M14 4.5a3 3 0 0 1 0 5M16.5 12.5c1.5.7 2.5 2.2 2.5 4.5" /></Icone>}
            >
              Usuários
            </Item>
          )}
        </nav>

        {eu.empresas.length > 1 && (
          <div className="px-3 pb-3">
            <div className="small sidebar-email mb-2">Trocar empresa</div>
            <div className="d-grid gap-2">
              {eu.empresas.map((e) => (
                <Button key={e} variant={e === empresa ? "light" : "outline-light"} className="fw-bold text-start"
                  aria-pressed={e === empresa} onClick={() => { onFechar(); if (e !== empresa) onTrocarEmpresa(e); }}>
                  {e === empresa ? "✓ " : ""}{EMPRESA[e] ?? e}
                </Button>
              ))}
            </div>
          </div>
        )}

        <Atualizar sync={sync} />

        <div className="mt-auto p-3 border-top border-secondary-subtle">
          <Button variant="outline-light" className="w-100" onClick={() => supabase.auth.signOut()}>
            Sair
          </Button>
        </div>
      </Offcanvas.Body>
    </Offcanvas>
  );
}
