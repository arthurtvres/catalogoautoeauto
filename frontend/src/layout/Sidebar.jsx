import { Badge, Button, Offcanvas } from "react-bootstrap";
import { IconeAtualizar, textoAtualizar } from "../compartilhado/BotaoAtualizar";
import { supabase } from "../lib/supabase";
import { EMPRESA, PAPEL, gereUsuarios, veAlertas, veRelatorios } from "../lib/formatar";

const Icone = ({ children }) => (
  <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{children}</svg>
);

function Item({ icone, children, onClick, ativo, numero }) {
  return (
    <button type="button" className={`sidebar-item${ativo ? " ativo" : ""}`} onClick={onClick}
      aria-current={ativo ? "page" : undefined}>
      {icone}
      <span>{children}</span>
      {numero > 0 && <span className="sidebar-numero" aria-label={`${numero} avisos`}>{numero > 99 ? "99+" : numero}</span>}
    </button>
  );
}

function Atualizar({ sync }) {
  const { estado, erro, pedindo, ativo, pedir } = sync;
  const travado = ativo || pedindo || (estado?.espera_segundos ?? 0) > 0;
  const aviso = erro || estado?.status === "erro";
  const texto = textoAtualizar(sync);
  const detalhe = texto === "Atualizar preço, estoque e última compra agora" ? "" : texto;
  return (
    <>
      <button type="button" className="sidebar-acao" disabled={travado} onClick={pedir}>
        <IconeAtualizar girando={ativo || pedindo} tamanho={16} />
        Atualizar preço e estoque
      </button>
      {detalhe && <div className={`sidebar-aviso${aviso ? " text-warning" : ""}`} role="status">{detalhe}</div>}
    </>
  );
}

// Conteúdo do menu (o mesmo na barra fixa do computador e na gaveta do celular).
// Para adicionar uma tela nova: um <Item> aqui, uma entrada em PAGINAS (Shell.jsx)
// e `ehGestor(eu)` se for só comprador/admin.
function Conteudo({ sync, empresa, onTrocarEmpresa, eu, pagina, alertas, onIr, onInicio, depois, comUsuario }) {
  const inicial = (eu.nome || eu.email || "?").trim().charAt(0).toUpperCase();
  const ir = (p) => () => { depois(); onIr(p); };

  return (
    <>
      <a href="/" className="sidebar-marca-topo" onClick={(e) => { e.preventDefault(); depois(); onInicio(); }}
        title="Voltar para o início">
        <span className="logo-caixa">
          {empresa === "autoleve" ? (
            <img src="/images/logo-autoleve.png" alt="AutoLeve" className="logo-leve" />
          ) : (
            <img src="/images/logo.png" alt="Auto & Auto" className="logo-mark" />
          )}
        </span>
      </a>

      <nav className="sidebar-menu">
        {/* // Relatórios */}
        {veRelatorios(eu) && (
          <Item ativo={pagina === "painel"} onClick={ir("painel")}
            icone={<Icone><rect x="3" y="3" width="6" height="8" rx="1" /><rect x="11" y="3" width="6" height="5" rx="1" /><rect x="3" y="13" width="6" height="4" rx="1" /><rect x="11" y="10" width="6" height="7" rx="1" /></Icone>}>
            Dashboard
          </Item>
        )}
        {/* // Catálogo */}
        <Item ativo={pagina === "catalogo"} onClick={ir("catalogo")}
          icone={<Icone><path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H16v13H5.5A1.5 1.5 0 0 0 4 17.5v-13z" /><path d="M4 17.5A1.5 1.5 0 0 0 5.5 19H16" /><path d="M8 7h5" /></Icone>}>
          Catálogo
        </Item>
        {/* //Relatorios */}
        {veRelatorios(eu) && (
          <Item ativo={pagina === "relatorios"} onClick={ir("relatorios")}
            icone={<Icone><path d="M3 17V9M8 17V4M13 17v-6M18 17V7" /></Icone>}>
            Relatórios
          </Item>
        )}
        {/* // Alertas   */}
        {veAlertas(eu) && (
          <Item ativo={pagina === "alertas"} onClick={ir("alertas")} numero={alertas}
            icone={<Icone><path d="M10 3a5 5 0 0 0-5 5v3l-1.5 3h13L15 11V8a5 5 0 0 0-5-5z" /><path d="M8 17a2 2 0 0 0 4 0" /></Icone>}>
            Alertas
          </Item>
        )}
        {/* Usuarios */}
        {gereUsuarios(eu) && (
          <Item ativo={pagina === "usuarios"} onClick={ir("usuarios")}
            icone={<Icone><circle cx="8" cy="7" r="3" /><path d="M2 17c0-3 2.7-5 6-5s6 2 6 5" /><path d="M14 4.5a3 3 0 0 1 0 5M16.5 12.5c1.5.7 2.5 2.2 2.5 4.5" /></Icone>}>
            Usuários
          </Item>
        )}
      </nav>

      {eu.empresas.length > 1 && (
        <>
          <div className="sidebar-secao">Empresa</div>
          <div className="sidebar-empresas" role="group" aria-label="Empresa">
            {eu.empresas.map((e) => (
              <button key={e} type="button" aria-pressed={e === empresa}
                onClick={() => { depois(); if (e !== empresa) onTrocarEmpresa(e); }}>
                {EMPRESA[e] ?? e}
              </button>
            ))}
          </div>
        </>
      )}

      <div className="sidebar-secao">Ações</div>
      <Atualizar sync={sync} />

      {comUsuario && (
      <div className="mt-auto">
          <div className="sidebar-quem">
            <div className="sidebar-avatar" aria-hidden="true">{inicial}</div>
            <div className="min-w-0">
              <div className="fw-semibold text-truncate">{eu.nome}</div>
              <div className="small text-truncate sidebar-email" title={eu.email}>{eu.email}</div>
              <Badge bg="light" text="dark" className="mt-1 fw-semibold">{PAPEL[eu.papel]}</Badge>
            </div>
          </div>
          <div className="sidebar-sair">
            <Button size="sm" variant="outline-light" className="w-100" onClick={() => supabase.auth.signOut()}>Sair</Button>
          </div>
        </div>
      )}
    </>
  );
}

// fixa = computador (barra sempre aberta à esquerda); senão, gaveta aberta pelo botão do menu.
export default function Sidebar({ fixa, aberto, onFechar, ...resto }) {
  if (fixa) {
    return (
      <aside className="sidebar-fixa" aria-label="Menu">
        <Conteudo {...resto} depois={() => {}} comUsuario={false} />
      </aside>
    );
  }
  return (
    <Offcanvas show={aberto} onHide={onFechar} placement="start" className="sidebar-marca" aria-label="Menu">
      <Offcanvas.Header closeButton closeVariant="white">
        <Offcanvas.Title as="span" className="brand-nome fs-6">Menu</Offcanvas.Title>
      </Offcanvas.Header>
      <Offcanvas.Body className="d-flex flex-column p-0">
        <Conteudo {...resto} depois={onFechar} comUsuario />
      </Offcanvas.Body>
    </Offcanvas>
  );
}
