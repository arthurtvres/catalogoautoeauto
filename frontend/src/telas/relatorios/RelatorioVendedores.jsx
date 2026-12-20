import { useEffect, useState } from "react";
import { Alert, Button, Container, Form, Spinner, Table } from "react-bootstrap";
import BotaoExportar from "../../compartilhado/BotaoExportar";
import Dica from "../../compartilhado/Dica";
import { api } from "../../lib/api";
import AjudaPagina from "../../compartilhado/AjudaPagina";
import UsuarioTopo from "../../compartilhado/UsuarioTopo";
import TituloOrdenavel from "../../compartilhado/TituloOrdenavel";
import { dinheiro, nomeMes, pode, quantidade } from "../../lib/formatar";

const MEDALHAS = { 1: "🥇", 2: "🥈", 3: "🥉" };

function Variacao({ item }) {
  if (item.valor_anterior == null) return <span className="rel-badge rel-badge-igual" title="Não vendeu no mês anterior">novo</span>;
  if (item.variacao_pct == null) return <span className="rel-badge rel-badge-igual">—</span>;
  const sobe = item.variacao_pct > 0;
  const igual = item.variacao_pct === 0;
  return (
    <span className={`rel-badge ${igual ? "rel-badge-igual" : sobe ? "rel-badge-sobe" : "rel-badge-desce"}`}
      title={`Mês anterior: ${dinheiro(item.valor_anterior)}`}>
      {igual ? "=" : sobe ? "▲" : "▼"} {Math.abs(item.variacao_pct).toLocaleString("pt-BR")}%
    </span>
  );
}

function Posicao({ item }) {
  const ant = item.posicao_anterior;
  const dif = ant == null ? null : ant - item.posicao; // positivo = subiu no ranking
  return (
    <span className="rel-pos">
      {MEDALHAS[item.posicao] && <span className="rel-medalha" aria-hidden="true">{MEDALHAS[item.posicao]}</span>}
      {item.posicao}º
      {dif ? <small className={dif > 0 ? "rel-sobe ms-1" : "rel-desce ms-1"} title={`Era o ${ant}º no mês anterior`}>{dif > 0 ? "↑" : "↓"}{Math.abs(dif)}</small> : null}
    </span>
  );
}

// Ranking de vendas por vendedor (comprador, acesso geral e admin): quem mais vendeu e lucrou no mês.
export default function RelatorioVendedores({ eu, versao, fixa, onMenu, onIr }) {
  const verFat = pode(eu, "ver_faturamento");
  const verLucro = pode(eu, "ver_lucro");
  const [meses, setMeses] = useState(null);
  const [mes, setMes] = useState("");
  const [texto, setTexto] = useState("");
  const [ordem, setOrdem] = useState(verFat ? "valor" : "pedidos"); // sem faturamento liberado, começa por pedidos
  const [crescente, setCrescente] = useState(false);
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    api.vendedoresMeses().then((r) => { setMeses(r.meses); if (r.meses[0]) setMes(r.meses[0]); }).catch(() => setMeses([]));
  }, [versao]);

  useEffect(() => {
    if (!mes) { if (meses) setCarregando(false); return undefined; }
    const controle = new AbortController();
    setCarregando(true);
    setErro("");
    api.vendedoresRanking({ mes, ordem, crescente: crescente ? "true" : "false" }, controle.signal)
      .then((r) => { setResultado(r); setErro(""); setCarregando(false); })
      .catch((e) => {
        if (e.name === "AbortError") return;
        setResultado(null);
        setErro(e.message || "Algo deu errado. Tente de novo.");
        setCarregando(false);
      });
    return () => controle.abort();
  }, [mes, ordem, crescente, tentativa, versao, meses]);

  // Clicar no título ordena por ele (maior primeiro); clicar de novo inverte.
  function ordenarPor(coluna) {
    if (coluna === ordem) setCrescente(!crescente);
    else { setOrdem(coluna); setCrescente(false); }
  }
  const Titulo = (p) => <TituloOrdenavel ordem={ordem} crescente={crescente} onOrdenar={ordenarPor} {...p} />;

  const busca = texto.trim().toLowerCase();
  const itens = (resultado?.itens ?? []).filter((i) => !busca || i.nome.toLowerCase().includes(busca));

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
              <div className="titulo-linha"><span className="brand-nome">Ranking de vendedores</span><AjudaPagina chave="vendedores" /></div>
              <small className="d-block"><a href="#/relatorios" className="rel-voltar" onClick={(e) => { e.preventDefault(); onIr?.("relatorios"); }}>← Todos os relatórios</a></small>
            </div>
            {fixa && <div className="ms-auto"><UsuarioTopo eu={eu} /></div>}
          </Container>
        </div>
        <div className="barra-filtros">
          <Container fluid style={{ maxWidth: 1280 }}>
            <div className="row g-2 align-items-center">
              <div className="col-6 col-md-3">
                <Form.Select value={mes} onChange={(e) => setMes(e.target.value)} aria-label="Mês" disabled={!meses?.length}>
                  {meses && meses.length === 0 && <option value="">Sem dados</option>}
                  {(meses ?? []).map((m) => <option key={m} value={m}>{nomeMes(m)}</option>)}
                </Form.Select>
              </div>
              <div className="col-12 col-md-5 order-3 order-md-0">
                <Form.Control type="search" placeholder="Filtrar por vendedor..." value={texto}
                  onChange={(e) => setTexto(e.target.value)} aria-label="Filtrar vendedor" />
              </div>
              <div className="col-6 col-md-3 col-lg-2 ms-md-auto">
                <BotaoExportar desativado={!mes} gerar={(formato) => api.exportarVendedores({ formato, mes, ordem, crescente: crescente ? "true" : "false" })} />
              </div>
            </div>
          </Container>
        </div>
      </div>

      <Container fluid style={{ maxWidth: 1280 }} className="py-3">
        {meses && meses.length === 0 && !erro && (
          <Alert variant="light" className="border text-center py-4">
            Ainda não há vendas por vendedor carregadas. Use “Atualizar agora” no menu para buscar do sistema.
          </Alert>
        )}

        {erro && (
          <Alert variant="danger" className="d-flex justify-content-between align-items-center gap-3">
            <span>{erro}</span>
            <Button size="sm" variant="outline-danger" onClick={() => setTentativa((n) => n + 1)}>Tentar de novo</Button>
          </Alert>
        )}

        {resultado && (
          <>
            <div className="rel-cards">
              <div className="rel-card">
                <span className="rel-card-rotulo"><Dica texto="Vendedores com pedido faturado no mês.">Vendedores com vendas</Dica></span>
                <strong className="rel-card-valor">{resultado.total.toLocaleString("pt-BR")}</strong>
                <span className="rel-card-sub">em {nomeMes(resultado.mes)}</span>
              </div>
              {resultado.totais && (
                <>
                  {resultado.totais.faturamento != null && (
                  <div className="rel-card">
                    <span className="rel-card-rotulo"><Dica texto="Soma do vendido no mês.">Faturamento</Dica></span>
                    <strong className="rel-card-valor">{dinheiro(resultado.totais.faturamento)}</strong>
                    <span className="rel-card-sub">em {nomeMes(resultado.mes)}</span>
                  </div>
                  )}
                  {resultado.totais.lucro != null && (
                  <div className="rel-card">
                    <span className="rel-card-rotulo"><Dica texto="Faturamento − custo.">Lucro</Dica></span>
                    <strong className="rel-card-valor rel-card-lucro">{dinheiro(resultado.totais.lucro)}</strong>
                    <span className="rel-card-sub">em {nomeMes(resultado.mes)}</span>
                  </div>
                  )}
                </>
              )}
              <div className="rel-card">
                <span className="rel-card-rotulo"><Dica texto="Base da Variação.">Comparado com</Dica></span>
                <strong className="rel-card-valor">{nomeMes(resultado.mes_anterior)}</strong>
                <span className="rel-card-sub">mês anterior{carregando && <Spinner size="sm" className="ms-2" />}</span>
              </div>
            </div>
            <h2 className="rel-titulo">Ranking de vendedores</h2>
            <div className="table-responsive" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
              <Table size="sm" className="rel-tabela align-middle">
                <thead>
                  <tr>
                    <th><Dica texto="Posição no ranking. Seta = mudança vs. mês anterior.">Pos.</Dica></th>
                    <th>Vendedor</th>
                    <Titulo coluna="pedidos" dica="Pedidos faturados no mês.">Pedidos</Titulo>
                    {verFat && <Titulo coluna="variacao" dica="Crescimento vs. mês anterior, em %.">Variação</Titulo>}
                    {verFat && <Titulo coluna="valor" dica="Preço × quantidade vendida no mês.">Vendido</Titulo>}
                    {verLucro && <Titulo coluna="lucro" dica="Vendido − custo.">Lucro</Titulo>}
                    {verFat && <th className="num"><Dica texto="Vendido ÷ pedidos.">Ticket médio</Dica></th>}
                  </tr>
                </thead>
                <tbody>
                  {itens.map((i) => (
                    <tr key={i.vendedor_id} className={i.posicao <= 3 ? "rel-top" : undefined}>
                      <td><Posicao item={i} /></td>
                      <td style={{ minWidth: 200 }}>{i.nome}</td>
                      <td className="num fw-semibold">{quantidade(i.pedidos)}</td>
                      {verFat && <td className="num"><Variacao item={i} /></td>}
                      {verFat && <td className="num">{dinheiro(i.valor)}</td>}
                      {verLucro && <td className="num rel-col-lucro">{dinheiro(i.lucro)}</td>}
                      {verFat && <td className="num">{dinheiro(i.ticket_medio)}</td>}
                    </tr>
                  ))}
                </tbody>
              </Table>
            </div>
            {itens.length === 0 && !carregando && (
              <Alert variant="light" className="border text-center py-4">Nenhum vendedor encontrado nesse mês.</Alert>
            )}
          </>
        )}
        {!resultado && carregando && <div className="d-flex justify-content-center py-5"><Spinner /></div>}
      </Container>
    </div>
  );
}
