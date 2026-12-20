import { useEffect, useState } from "react";
import { Alert, Button, Form, Pagination, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import useConsulta from "../../lib/useConsulta";
import { dinheiro, dinheiroPreciso, dataBR, nomeMes, pode, quantidade } from "../../lib/formatar";
import BotaoExportar from "../../compartilhado/BotaoExportar";
import Dica from "../../compartilhado/Dica";
import CascaTela from "../../compartilhado/CascaTela";
import TituloOrdenavel from "../../compartilhado/TituloOrdenavel";

const POR_PAGINA = 50;
const CRESCENTE_PRIMEIRO = new Set(["ultima_venda", "nome"]); // para estas, o primeiro clique é do mais antigo / A-Z

// Estoque parado: produtos com estoque e nenhuma venda na janela escolhida. Mostra o dinheiro preso (custo da última compra).
export default function RelatorioEstoqueParado({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const verCusto = pode(eu, "ver_custo");
  const [janela, setJanela] = useState(6);
  const [texto, setTexto] = useState("");
  const [busca, setBusca] = useState("");
  const [pagina, setPagina] = useState(1);
  const [ordem, setOrdem] = useState(verCusto ? "valor" : "estoque");
  const [crescente, setCrescente] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => { setBusca(texto.trim()); setPagina(1); }, 350);
    return () => clearTimeout(t);
  }, [texto]);

  const { resultado, carregando, erro, tentar } = useConsulta(
    (sinal) => api.estoqueParado({ janela, busca, pagina, por_pagina: POR_PAGINA, ordem, crescente: crescente ? "true" : "false" }, sinal),
    [janela, busca, pagina, ordem, crescente, versao, empresa],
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
        <Form.Select value={janela} onChange={(e) => { setJanela(Number(e.target.value)); setPagina(1); }} aria-label="Sem vendas há">
          <option value={3}>Sem vendas há 3 meses</option>
          <option value={6}>Sem vendas há 6 meses</option>
          <option value={12}>Sem vendas há 12 meses</option>
        </Form.Select>
      </div>
      <div className="col-12 col-md-5 order-3 order-md-0">
        <Form.Control type="search" placeholder="Filtrar por nome ou código..." value={texto}
          onChange={(e) => setTexto(e.target.value)} aria-label="Filtrar produto" />
      </div>
      <div className="col-6 col-md-3 col-lg-2 ms-md-auto">
        <BotaoExportar gerar={(formato) => api.exportarEstoqueParado({ formato, janela, busca, ordem, crescente: crescente ? "true" : "false" })} />
      </div>
    </>
  );

  return (
    <CascaTela titulo="Estoque parado" ajuda="estoque-parado" eu={eu} fixa={fixa} onMenu={onMenu} onIr={onIr} filtros={filtros}>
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
              <span className="rel-card-rotulo"><Dica texto="Tem estoque e não vendeu nada no período.">Produtos parados</Dica></span>
              <strong className="rel-card-valor">{t.produtos.toLocaleString("pt-BR")}</strong>
              <span className="rel-card-sub">sem venda desde {nomeMes(resultado.desde)}</span>
            </div>
            <div className="rel-card">
              <span className="rel-card-rotulo"><Dica texto="Estoque das duas lojas.">Unidades paradas</Dica></span>
              <strong className="rel-card-valor">{quantidade(t.unidades)}</strong>
              <span className="rel-card-sub">no estoque</span>
            </div>
            {t.valor_parado != null && (
              <div className="rel-card">
                <span className="rel-card-rotulo"><Dica texto="Estoque × custo da última compra.">Dinheiro parado (custo)</Dica></span>
                <strong className="rel-card-valor rel-card-lucro">{dinheiro(t.valor_parado)}</strong>
                <span className="rel-card-sub">{t.sem_custo ? `${t.sem_custo.toLocaleString("pt-BR")} sem custo conhecido` : "todos com custo"}</span>
              </div>
            )}
          </div>
          <h2 className="rel-titulo">Produtos parados{carregando && <Spinner size="sm" className="ms-2" />}</h2>
          <div className="table-responsive" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
            <Table size="sm" className="rel-tabela align-middle">
              <thead>
                <tr>
                  <th>Cód. Prod.</th>
                  <Titulo coluna="nome" esquerda dica="Ordem alfabética.">Produto</Titulo>
                  <th>Marca</th>
                  <Titulo coluna="estoque" dica="Estoque das duas lojas.">Estoque</Titulo>
                  <Titulo coluna="ultima_venda" dica="Último mês com venda. “Sem venda” = nenhuma em 13 meses.">Última venda</Titulo>
                  {verCusto && <th><Dica texto="Data da última compra.">Última compra</Dica></th>}
                  {verCusto && <th className="num"><Dica texto="Custo da última compra, por unidade.">Custo unit.</Dica></th>}
                  {verCusto && <Titulo coluna="valor" dica="Estoque × custo da última compra.">Valor parado</Titulo>}
                </tr>
              </thead>
              <tbody>
                {resultado.itens.map((i) => (
                  <tr key={i.produto_id}>
                    <td>{i.cod_produto ?? "—"}</td>
                    <td style={{ minWidth: 220 }}>{i.nome}</td>
                    <td>{i.marca ?? "—"}</td>
                    <td className="num fw-semibold">
                      {quantidade(i.estoque_total)}
                      {resultado.tem_maraba && <small className="d-block text-secondary fw-normal">Imp. {quantidade(i.estoque_imperatriz)} · Mar. {quantidade(i.estoque_maraba)}</small>}
                    </td>
                    <td className="num">{i.ultima_venda ? nomeMes(i.ultima_venda) : <span className="rel-badge rel-badge-desce">sem venda</span>}</td>
                    {verCusto && <td className="num">{dataBR(i.ultima_compra)}</td>}
                    {verCusto && <td className="num">{dinheiroPreciso(i.custo_unitario)}</td>}
                    {verCusto && <td className="num rel-col-lucro">{dinheiro(i.valor_parado)}</td>}
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
          {resultado.itens.length === 0 && !carregando && (
            <Alert variant="light" className="border text-center py-4">Nenhum produto parado com esse filtro. 🎉</Alert>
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
