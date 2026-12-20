import { useState } from "react";
import { Alert, Button, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import useConsulta from "../../lib/useConsulta";
import { quantidade } from "../../lib/formatar";
import ProdutoModal from "../catalogo/ProdutoModal";
import Dica from "../../compartilhado/Dica";
import CascaTela from "../../compartilhado/CascaTela";

const PASSO = 50;

// Seção que começa fechada: só o título e o número. Clicar no título abre a lista.
function Secao({ titulo, total, vazio, mais, verTudo, children }) {
  const [aberta, setAberta] = useState(false);
  return (
    <section className={`alerta-secao${aberta ? " aberta" : ""}`}>
      <div className="alerta-cabeca">
        <button type="button" className="alerta-titulo" onClick={() => setAberta(!aberta)} aria-expanded={aberta}>
          <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="alerta-seta"><path d="M7 4l6 6-6 6" /></svg>
          <span>{titulo}</span>
          <span className={`rel-badge ${total ? "rel-badge-desce" : "rel-badge-sobe"}`}>{total.toLocaleString("pt-BR")}</span>
        </button>
        {verTudo}
      </div>
      {aberta && (total === 0 ? <div className="painel-vazio mt-2">{vazio}</div> : (
        <div className="alerta-corpo">
          <div className="table-responsive"><Table size="sm" className="rel-tabela align-middle">{children}</Table></div>
          {mais}
        </div>
      ))}
    </section>
  );
}

// Tela de alertas: o que precisa de atenção agora. Cada lista só aparece para quem tem a permissão do assunto.
export default function Alertas({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const [limite, setLimite] = useState(PASSO);
  const [aberto, setAberto] = useState(null);
  const { resultado: r, carregando, erro, tentar } = useConsulta((sinal) => api.alertas(limite, sinal), [limite, versao, empresa]);
  const b = r?.blocos;

  async function abrir(id) {
    try { setAberto(await api.produto(id)); } catch { /* produto sumiu da lista: ignora */ }
  }
  const mais = (bloco) => bloco.itens.length < bloco.total && (
    <div className="text-center mt-2">
      <Button variant="outline-primary" size="sm" disabled={carregando} onClick={() => setLimite(limite + PASSO)}>
        Mostrar mais ({bloco.itens.length} de {bloco.total.toLocaleString("pt-BR")})
      </Button>
    </div>
  );
  const lista = (bloco) => (
    <>
      <thead><tr><th>Cód. Prod.</th><th>Produto</th><th>Marca</th><th className="num">Estoque</th></tr></thead>
      <tbody>{bloco.itens.map((i) => (
        <tr key={i.produto_id} className="linha-clicavel" onClick={() => abrir(i.produto_id)}>
          <td>{i.cod_produto ?? "—"}</td><td style={{ minWidth: 220 }}>{i.nome}</td><td>{i.marca ?? "—"}</td>
          <td className="num fw-semibold">{quantidade(i.estoque_imperatriz + i.estoque_maraba)}</td>
        </tr>
      ))}</tbody>
    </>
  );

  return (
    <CascaTela titulo="Alertas" ajuda="alertas" subtitulo="O que precisa de atenção agora" eu={eu} fixa={fixa} onMenu={onMenu} onIr={onIr}>
      {erro && (
        <Alert variant="danger" className="d-flex justify-content-between align-items-center gap-3">
          <span>{erro}</span><Button size="sm" variant="outline-danger" onClick={tentar}>Tentar de novo</Button>
        </Alert>
      )}
      {!r && carregando && <div className="d-flex justify-content-center py-5"><Spinner /></div>}
      {r && (
        <>
          {b.ruptura && (
            <Secao titulo="Ruptura" total={b.ruptura.total} vazio="Nenhum produto em ruptura. 🎉" mais={mais(b.ruptura)}
              verTudo={<a href="#/relatorios/ruptura" className="rel-voltar" onClick={(e) => { e.preventDefault(); onIr?.("relatorios/ruptura"); }}>Ver relatório →</a>}>
              <thead><tr><th className="c-sit">Situação</th><th>Cód. Prod.</th><th>Produto</th><th className="num"><Dica texto="Média mensal dos últimos 3 meses.">Giro/mês</Dica></th><th className="num"><Dica texto="Estoque − reservado, nas duas lojas.">Disponível</Dica></th><th className="num"><Dica texto="Quantos dias o estoque dura no ritmo atual.">Dura (dias)</Dica></th></tr></thead>
              <tbody>{b.ruptura.itens.map((i) => (
                <tr key={i.produto_id} className="linha-clicavel" onClick={() => abrir(i.produto_id)}>
                  <td><span className={`rel-badge ${i.situacao === "zerado" ? "rel-badge-desce" : "rel-badge-aviso"}`}>{i.situacao === "zerado" ? "Zerado" : "Baixo"}</span></td>
                  <td>{i.cod_produto ?? "—"}</td><td style={{ minWidth: 220 }}>{i.nome}</td>
                  <td className="num">{quantidade(i.giro_mensal)}</td><td className="num fw-semibold">{quantidade(i.disp_total)}</td>
                  <td className="num">{i.cobertura_dias == null ? "—" : quantidade(i.cobertura_dias)}</td>
                </tr>
              ))}</tbody>
            </Secao>
          )}
          {b.sem_preco && <Secao titulo="Com estoque e sem preço" total={b.sem_preco.total} vazio="Todos os produtos com estoque têm preço. 🎉" mais={mais(b.sem_preco)}>{lista(b.sem_preco)}</Secao>}
          {b.sem_custo && <Secao titulo="Com estoque e sem custo" total={b.sem_custo.total} vazio="Todos os produtos com estoque têm custo. 🎉" mais={mais(b.sem_custo)}>{lista(b.sem_custo)}</Secao>}
          {Object.keys(b).length === 0 && <Alert variant="light" className="border text-center py-4">Nenhum alerta liberado para você.</Alert>}
        </>
      )}
      {aberto && <ProdutoModal produto={aberto} eu={eu} onFechar={() => setAberto(null)} onAtualizado={setAberto} />}
    </CascaTela>
  );
}
