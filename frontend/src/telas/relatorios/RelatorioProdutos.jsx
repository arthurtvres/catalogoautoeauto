import { useEffect, useState } from "react";
import { Alert, Button, Container, Form, Pagination, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import AjudaPagina from "../../compartilhado/AjudaPagina";
import UsuarioTopo from "../../compartilhado/UsuarioTopo";
import { dinheiro, nomeMes, pode, quantidade } from "../../lib/formatar";
import BotaoExportar from "../../compartilhado/BotaoExportar";
import Dica from "../../compartilhado/Dica";
import TituloOrdenavel from "../../compartilhado/TituloOrdenavel";

const POR_PAGINA = 50;
const MEDALHAS = { 1: "🥇", 2: "🥈", 3: "🥉" };

function Variacao({ item }) {
  if (item.quantidade_anterior == null) return <span className="rel-badge rel-badge-igual" title="Não vendeu no mês anterior">novo</span>;
  if (item.variacao_pct == null) return <span className="rel-badge rel-badge-igual">—</span>;
  const sobe = item.variacao_pct > 0;
  const igual = item.variacao_pct === 0;
  return (
    <span className={`rel-badge ${igual ? "rel-badge-igual" : sobe ? "rel-badge-sobe" : "rel-badge-desce"}`}
      title={`Mês anterior: ${quantidade(item.quantidade_anterior)} un.`}>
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

// Ranking de vendas por produto (só comprador/admin): quantidade, valor, lucro e comparação com o mês anterior.
export default function Relatorios({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const [meses, setMeses] = useState(null);
  const [mes, setMes] = useState("");
  const [texto, setTexto] = useState("");
  const [busca, setBusca] = useState("");
  const verFat = pode(eu, "ver_faturamento");
  const verLucro = pode(eu, "ver_lucro");
  const [pagina, setPagina] = useState(1);
  const [ordem, setOrdem] = useState("quantidade");
  const [crescente, setCrescente] = useState(false);
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    api.relatorioMeses().then((r) => { setMeses(r.meses); if (r.meses[0]) setMes(r.meses[0]); }).catch(() => setMeses([]));
  }, [versao]);

  useEffect(() => {
    const t = setTimeout(() => { setBusca(texto.trim()); setPagina(1); }, 350);
    return () => clearTimeout(t);
  }, [texto]);

  useEffect(() => {
    if (!mes) { if (meses) setCarregando(false); return undefined; }
    const controle = new AbortController();
    setCarregando(true);
    setErro("");
    api.relatorioRanking({ mes, busca, pagina, por_pagina: POR_PAGINA, ordem, crescente: crescente ? "true" : "false" }, controle.signal)
      .then((r) => { setResultado(r); setErro(""); setCarregando(false); })
      .catch((e) => {
        if (e.name === "AbortError") return;
        setResultado(null);
        setErro(e.message || "Algo deu errado. Tente de novo.");
        setCarregando(false);
      });
    return () => controle.abort();
  }, [mes, busca, pagina, ordem, crescente, tentativa, versao, meses]);

  // Clicar no título ordena por ele (mais alto primeiro); clicar de novo inverte.
  function ordenarPor(coluna) {
    if (coluna === ordem) setCrescente(!crescente);
    else { setOrdem(coluna); setCrescente(false); }
    setPagina(1);
  }
  const Titulo = (p) => <TituloOrdenavel ordem={ordem} crescente={crescente} onOrdenar={ordenarPor} {...p} />;

  const totalPaginas = resultado ? Math.max(1, Math.ceil(resultado.total / POR_PAGINA)) : 1;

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
            <div className="titulo-linha"><span className="brand-nome">Ranking de produtos</span><AjudaPagina chave="produtos" /></div>
            <small className="d-block"><a href="#/relatorios" className="rel-voltar" onClick={(e) => { e.preventDefault(); onIr?.("relatorios"); }}>← Todos os relatórios</a></small>
          </div>
          {fixa && <div className="ms-auto"><UsuarioTopo eu={eu} /></div>}
          </Container>
        </div>
        <div className="barra-filtros">
          <Container fluid style={{ maxWidth: 1280 }}>
            <div className="row g-2 align-items-center">
              <div className="col-6 col-md-3">
                <Form.Select value={mes} onChange={(e) => { setMes(e.target.value); setPagina(1); }} aria-label="Mês" disabled={!meses?.length}>
                  {meses && meses.length === 0 && <option value="">Sem dados</option>}
                  {(meses ?? []).map((m) => <option key={m} value={m}>{nomeMes(m)}</option>)}
                </Form.Select>
              </div>
              <div className="col-12 col-md-5 order-3 order-md-0">
                <Form.Control type="search" placeholder="Filtrar por nome ou código..." value={texto}
                  onChange={(e) => setTexto(e.target.value)} aria-label="Filtrar produto" />
              </div>
              <div className="col-6 col-md-3 col-lg-2 ms-md-auto">
                <BotaoExportar desativado={!mes} gerar={(formato) => api.exportarRanking({ formato, mes, busca, ordem, crescente: crescente ? "true" : "false" })} />
              </div>
            </div>
          </Container>
        </div>
      </div>

      <Container fluid style={{ maxWidth: 1280 }} className="py-3">
        {meses && meses.length === 0 && !erro && (
          <Alert variant="light" className="border text-center py-4">
            Ainda não há vendas carregadas. Use “Atualizar agora” no menu para buscar do sistema.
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
                <span className="rel-card-rotulo"><Dica texto="Produtos diferentes vendidos no mês.">Produtos vendidos</Dica></span>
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
            <h2 className="rel-titulo">Ranking de produtos</h2>
            <div className="table-responsive" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
              <Table size="sm" className="rel-tabela align-middle">
                <thead>
                  <tr>
                    <th><Dica texto="Posição no ranking. Seta = mudança vs. mês anterior.">Pos.</Dica></th>
                    <th>Cód. Prod.</th><th>Produto</th>
                    <Titulo coluna="quantidade" dica="Unidades vendidas no mês.">Qtd.</Titulo>
                    <Titulo coluna="variacao" dica="Crescimento vs. mês anterior, em %.">Variação</Titulo>
                    {verFat && <Titulo coluna="valor" dica="Preço × quantidade vendida no mês.">Vendido</Titulo>}
                    {verLucro && <Titulo coluna="lucro" dica="Vendido − custo.">Lucro</Titulo>}
                    {verFat && verLucro && <Titulo coluna="margem" dica="Lucro ÷ vendido, em %. De cada R$ 100 vendidos, quanto vira lucro.">Margem</Titulo>}
                  </tr>
                </thead>
                <tbody>
                  {resultado.itens.map((i) => (
                    <tr key={i.produto_id} className={i.posicao <= 3 ? "rel-top" : undefined}>
                      <td><Posicao item={i} /></td>
                      <td>{i.cod_produto ?? "—"}</td>
                      <td style={{ minWidth: 200 }}>{i.nome ?? `Produto ${i.produto_id} (fora do catálogo)`}</td>
                      <td className="num fw-semibold">{quantidade(i.quantidade)}</td>
                      <td className="num"><Variacao item={i} /></td>
                      {verFat && <td className="num">{dinheiro(i.valor)}</td>}
                      {verLucro && <td className="num rel-col-lucro">{dinheiro(i.lucro)}</td>}
                      {verFat && verLucro && <td className="num">{i.margem_pct == null ? "—" : `${i.margem_pct.toLocaleString("pt-BR")}%`}</td>}
                    </tr>
                  ))}
                </tbody>
              </Table>
            </div>
            {resultado.itens.length === 0 && !carregando && (
              <Alert variant="light" className="border text-center py-4">Nenhum produto encontrado nesse mês.</Alert>
            )}
            {totalPaginas > 1 && (
              <Pagination className="justify-content-center mt-3 flex-wrap">
                <Pagination.Prev disabled={pagina === 1} onClick={() => setPagina(pagina - 1)} />
                <Pagination.Item active>{pagina} de {totalPaginas}</Pagination.Item>
                <Pagination.Next disabled={pagina === totalPaginas} onClick={() => setPagina(pagina + 1)} />
              </Pagination>
            )}
          </>
        )}
        {!resultado && carregando && <div className="d-flex justify-content-center py-5"><Spinner /></div>}
      </Container>
    </div>
  );
}
