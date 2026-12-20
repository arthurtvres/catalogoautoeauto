import { supabase } from "../lib/supabase";
import { PAPEL } from "../lib/formatar";

// Quem está logado + sair (ícone de porta), no canto direito do cabeçalho (só no computador).
export default function UsuarioTopo({ eu }) {
  const inicial = (eu.nome || eu.email || "?").trim().charAt(0).toUpperCase();
  return (
    <div className="usuario-topo">
      <div className="sidebar-avatar" aria-hidden="true">{inicial}</div>
      <div className="usuario-topo-nome" title={eu.email}>
        <span>{eu.nome}</span>
        <small>{PAPEL[eu.papel]}</small>
      </div>
      <button type="button" className="btn-sair" onClick={() => supabase.auth.signOut()} aria-label="Sair" title="Sair">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><path d="M16 17l5-5-5-5" /><path d="M21 12H9" />
        </svg>
      </button>
    </div>
  );
}
