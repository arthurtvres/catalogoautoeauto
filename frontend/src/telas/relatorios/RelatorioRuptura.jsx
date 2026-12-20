import { useEffect, useState } from "react";
import { Alert, Button, Form, Pagination, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import useConsulta from "../../lib/useConsulta";
import { dinheiro, dataBR, nomeMes, pode, quantidade } from "../../lib/formatar";
import BotaoExportar from "../../compartilhado/BotaoExportar";
import Dica from "../../compartilhado/Dica";
import CascaTela from "../../compartilhado/CascaTela";
import TituloOrdenavel from "../../compartilhado/TituloOrdenavel";

const POR_PAGINA = 50;
const CRESCENTE_PRIMEIRO = new Set(["cobertura", "nome"]); // cobertura: o que acaba primeiro vem primeiro

// Ruptura: produtos que vendem com regularidade e estão zerados ou com estoque para poucos dias.
export default function RelatorioRuptura({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const verFat = pode(eu, "ver_faturamento");
  const verCusto = pode(eu, "ver_custo");
  const [dias, setDias] = useState(15);
  const [situacao, setSituacao] = useState("todos");
  const [texto, setTexto] = useState("");
  const [busca, setBusca] = useState("");
  const [pagina, setPagina] = useState(1);
  const [ordem, setOrdem] = useState(verFat ? "venda" : "giro");
  const [crescente, setCrescente] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => { setBusca(texto.trim()); setPagina(1); }, 350);
    return () => clearTimeout(t);
  }, [texto]);

  const { resultado, carregando, erro, tentar } = useConsulta(
    (sinal) => api.ruptura({ dias, situacao, busca, pagina, por_pagina: POR_PAGINA, ordem, crescente: crescente ? "true" : "false" }, sinal),
    [dias, situacao, busca, pagina, ordem, crescente, versao, empresa],
  );

  function ordenarPor(coluna) {
    if (coluna === ordem) setCrescente(!crescente);
    else { setOrdem(coluna); setCrescente(CRESCENTE_PRIMEIRO.has(coluna)); }
    setPagina(1);
  }
  const Titulo = (p) => <TituloOrdenavel ordem={ordem} crescente={crescente} onOrdenar={ordenarPor} {...p} />;
  const totalPaginas = resultado ? Math.max(1, Math.ceil(resultado.total / POR_PAGINA)) : 1;
  const t = resultado?.totais;
  const base = resultado?.meses_base?.map(nomeMes).join(", ");

  const filtros = (
    <>
      <div className="col-6 col-md-3 col-lg-2">
        <Form.Select value={situacao} onChange={(e) => { setSituacao(e.target.value); setPagina(1); }} aria-label="Situação">
          <option value="todos">Todos</option>
          <option value="zerado">Só zerados</option>
          <option value="baixo">Só estoque baixo</option>
        </Form.Select>
      </div>
      <div className="col-6 col-md-3 col-lg-3">
        <Form.Select value={dias} onChange={(e) => { setDias(Number(e.target.value)); setPagina(1); }} aria-label="Estoque baixo é o que dura">
          <option value={7}>Baixo = dura até 7 dias</option>
          <option value={15}>Baixo = dura até 15 dias</option>
          <option value={30}>Baixo = dura até 30 dias</option>
        </Form.Select>
      </div>
      <div className="col-12 col-md-4 order-3 order-md-0">
        <Form.Control type="search" placeholder="Filtrar por nome ou código..." value={texto}
          onChange={(e) => setTexto(e.target.value)} aria-label="Filtrar produto" />
      </div>
      <div className="col-6 col-md-2 ms-md-auto">
        <BotaoExportar gerar={(formato) => api.exportarRuptura({ formato, dias, situacao, busca, ordem, crescente: crescente ? "true" : "false" })} />
      </div>
    </>
  );

  return (
    <CascaTela titulo="Ruptura de estoque" ajuda="ruptura" eu={eu} fixa={fixa} onMenu={onMenu} onIr={onIr} filtros={filtros}>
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
              <span className="rel-card-rotulo"><Dica texto="Vende todo mês e não tem estoque disponível.">Zerados</Dica></span>
              <strong className="rel-card-valor" style={{ color: "var(--erro)" }}>{t.zerados.toLocaleString("pt-BR")}</strong>
              <span className="rel-card-sub">vendem e não têm estoque</span>
            </div>
            <div className="rel-card">
              <span className="rel-card-rotulo"><Dica texto={`Estoque para ${resultado.dias} dias ou menos.`}>Estoque baixo</Dica></span>
              <strong className="rel-card-valor" style={{ color: "var(--aviso)" }}>{t.baixos.toLocaleString("pt-BR")}</strong>
              <span className="rel-card-sub">duram até {resultado.dias} dias</span>
            </div>
            {t.venda_mensal_em_risco != null && (
              <div className="rel-card">
                <span className="rel-card-rotulo"><Dica texto="Quanto se vende por mês dos zerados.">Venda mensal em risco</Dica></span>
                <strong className="rel-card-valor rel-card-lucro">{dinheiro(t.venda_mensal_em_risco)}</strong>
                <span className="rel-card-sub">dos produtos zerados</span>
              </div>
            )}
          </div>
          <p className="small text-secondary mb-2">Giro calculado com {base}. Disponível = estoque − reservado.</p>
          <h2 className="rel-titulo">Produtos em ruptura{carregando && <Spinner size="sm" className="ms-2" />}</h2>
          <div className="table-responsive" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
            <Table size="sm" className="rel-tabela align-middle">
              <thead>
                <tr>
                  <th>Situação</th><th>Cód. Prod.</th>
                  <Titulo coluna="nome" esquerda dica="Ordem alfabética.">Produto</Titulo>
                  <Titulo coluna="giro" dica="Média mensal dos últimos 3 meses.">Giro/mês</Titulo>
                  {verFat && <Titulo coluna="venda" dica="Média mensal em R$ dos últimos 3 meses.">Venda/mês</Titulo>}
                  {resultado.tem_maraba && <th className="num"><Dica texto="Estoque − reservado, na loja.">Imperatriz</Dica></th>}
                  {resultado.tem_maraba && <th className="num">Marabá</th>}
                  <th className="num"><Dica texto="Estoque − reservado, nas duas lojas.">Disponível</Dica></th>
                  <Titulo coluna="cobertura" dica="Quantos dias o estoque dura no ritmo atual.">Dura (dias)</Titulo>
                  {verCusto && <th className="num"><Dica texto="Data da última compra.">Última compra</Dica></th>}
                </tr>
              </thead>
              <tbody>
                {resultado.itens.map((i) => (
                  <tr key={i.produto_id}>
                    <td><span className={`rel-badge ${i.situacao === "zerado" ? "rel-badge-desce" : "rel-badge-aviso"}`}>{i.situacao === "zerado" ? "Zerado" : "Baixo"}</span></td>
                    <td>{i.cod_produto ?? "—"}</td>
                    <td style={{ minWidth: 220 }}>{i.nome}</td>
                    <td className="num fw-semibold">{quantidade(i.giro_mensal)}</td>
                    {verFat && <td className="num">{dinheiro(i.venda_mensal)}</td>}
                    {resultado.tem_maraba && <td className="num">{quantidade(i.disp_imperatriz)}</td>}
                    {resultado.tem_maraba && <td className="num">{quantidade(i.disp_maraba)}</td>}
                    <td className="num fw-semibold">{quantidade(i.disp_total)}</td>
                    <td className="num">{i.cobertura_dias == null ? "—" : quantidade(i.cobertura_dias)}</td>
                    {verCusto && <td className="num">{dataBR(i.ultima_compra)}</td>}
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
          {resultado.itens.length === 0 && !carregando && (
            <Alert variant="light" className="border text-center py-4">Nenhum produto em ruptura com esse filtro. 🎉</Alert>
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
