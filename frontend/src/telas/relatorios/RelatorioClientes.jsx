import { useEffect, useState } from "react";
import { Alert, Button, Form, Pagination, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import useConsulta from "../../lib/useConsulta";
import { dinheiro, dataBR, pode } from "../../lib/formatar";
import BotaoExportar from "../../compartilhado/BotaoExportar";
import Dica from "../../compartilhado/Dica";
import CascaTela from "../../compartilhado/CascaTela";
import TituloOrdenavel from "../../compartilhado/TituloOrdenavel";

const POR_PAGINA = 50;
const CRESCENTE_PRIMEIRO = new Set(["nome"]); // "dias": o primeiro clique mostra quem está há mais tempo sem comprar

// Clientes que pararam de comprar: última compra há N dias ou mais, entre os que compraram pelo menos X vezes em 12 meses.
export default function RelatorioClientes({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const verValor = pode(eu, "ver_faturamento");
  const [dias, setDias] = useState(60);
  const [pedidosMin, setPedidosMin] = useState(2);
  const [texto, setTexto] = useState("");
  const [busca, setBusca] = useState("");
  const [pagina, setPagina] = useState(1);
  const [ordem, setOrdem] = useState("dias");
  const [crescente, setCrescente] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => { setBusca(texto.trim()); setPagina(1); }, 350);
    return () => clearTimeout(t);
  }, [texto]);

  const { resultado, carregando, erro, tentar } = useConsulta(
    (sinal) => api.clientesParados({ dias, pedidos_min: pedidosMin, busca, pagina, por_pagina: POR_PAGINA, ordem, crescente: crescente ? "true" : "false" }, sinal),
    [dias, pedidosMin, busca, pagina, ordem, crescente, versao, empresa],
  );

  function ordenarPor(coluna) {
    if (coluna === ordem) setCrescente(!crescente);
    else { setOrdem(coluna); setCrescente(CRESCENTE_PRIMEIRO.has(coluna)); }
    setPagina(1);
  }
  const Titulo = (p) => <TituloOrdenavel ordem={ordem} crescente={crescente} onOrdenar={ordenarPor} {...p} />;
  const totalPaginas = resultado ? Math.max(1, Math.ceil(resultado.total / POR_PAGINA)) : 1;
  const t = resultado?.totais;

  const filtros = (
    <>
      <div className="col-6 col-md-3">
        <Form.Select value={dias} onChange={(e) => { setDias(Number(e.target.value)); setPagina(1); }} aria-label="Sem comprar há">
          <option value={30}>Sem comprar há 30 dias</option>
          <option value={60}>Sem comprar há 60 dias</option>
          <option value={90}>Sem comprar há 90 dias</option>
        </Form.Select>
      </div>
      <div className="col-6 col-md-3">
        <Form.Select value={pedidosMin} onChange={(e) => { setPedidosMin(Number(e.target.value)); setPagina(1); }} aria-label="Pedidos no mínimo">
          <option value={1}>Pelo menos 1 pedido</option>
          <option value={2}>Pelo menos 2 pedidos</option>
          <option value={3}>Pelo menos 3 pedidos</option>
          <option value={5}>Pelo menos 5 pedidos</option>
        </Form.Select>
      </div>
      <div className="col-12 col-md-3 order-3 order-md-0">
        <Form.Control type="search" placeholder="Nome, e-mail ou telefone..." value={texto}
          onChange={(e) => setTexto(e.target.value)} aria-label="Filtrar cliente" />
      </div>
      <div className="col-6 col-md-3 col-lg-2 ms-md-auto">
        <BotaoExportar gerar={(formato) => api.exportarClientes({ formato, dias, pedidos_min: pedidosMin, busca, ordem, crescente: crescente ? "true" : "false" })} />
      </div>
    </>
  );

  return (
    <CascaTela titulo="Clientes que pararam de comprar" ajuda="clientes" eu={eu} fixa={fixa} onMenu={onMenu} onIr={onIr} filtros={filtros}>
      {erro && (
        <Alert variant="danger" className="d-flex justify-content-between align-items-center gap-3">
          <span>{erro}</span>
          <Button size="sm" variant="outline-danger" onClick={tentar}>Tentar de novo</Button>
        </Alert>
      )}
      {resultado && (
        <>
          <div className="rel-cards">
            <div className="rel-card">
              <span className="rel-card-rotulo"><Dica texto="Compraram antes e sumiram.">Clientes parados</Dica></span>
              <strong className="rel-card-valor">{t.clientes.toLocaleString("pt-BR")}</strong>
              <span className="rel-card-sub">sem comprar há {resultado.dias} dias ou mais</span>
            </div>
            {t.valor != null && (
              <div className="rel-card">
                <span className="rel-card-rotulo"><Dica texto="O que eles compraram em 12 meses.">Valor que compravam</Dica></span>
                <strong className="rel-card-valor rel-card-lucro">{dinheiro(t.valor)}</strong>
                <span className="rel-card-sub">desde {dataBR(resultado.dados_desde)}</span>
              </div>
            )}
          </div>
          <h2 className="rel-titulo">Clientes{carregando && <Spinner size="sm" className="ms-2" />}</h2>
          <div className="table-responsive" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
            <Table size="sm" className="rel-tabela align-middle">
              <thead>
                <tr>
                  <Titulo coluna="nome" esquerda dica="Ordem alfabética.">Cliente</Titulo>
                  <th>E-mail</th>
                  <th>Telefone</th>
                  <th className="num">Última compra</th>
                  <Titulo coluna="dias" dica="Dias desde a última compra.">Sem comprar</Titulo>
                  <Titulo coluna="pedidos" dica="Pedidos em 12 meses.">Pedidos</Titulo>
                </tr>
              </thead>
              <tbody>
                {resultado.itens.map((i) => (
                  <tr key={i.cliente_id}>
                    <td style={{ minWidth: 220 }}>{i.nome}</td>
                    <td>{i.email ?? "—"}</td>
                    <td>{i.telefone ?? "—"}</td>
                    <td className="num">{dataBR(i.ultima_compra)}</td>
                    <td className="num fw-semibold">{i.dias_sem_comprar} dias</td>
                    <td className="num">{i.pedidos}</td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
          {resultado.itens.length === 0 && !carregando && (
            <Alert variant="light" className="border text-center py-4">Nenhum cliente parado com esse filtro. 🎉</Alert>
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
    </CascaTela>
  );
}
