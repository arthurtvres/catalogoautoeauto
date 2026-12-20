import { useState } from "react";
import { Alert, Button, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import useConsulta from "../../lib/useConsulta";
import { dinheiro, nomeMes, quantidade } from "../../lib/formatar";
import Dica from "../../compartilhado/Dica";
import CascaTela from "../../compartilhado/CascaTela";

function Variacao({ pct }) {
  if (pct == null) return null;
  const igual = pct === 0;
  return (
    <span className={`rel-badge ${igual ? "rel-badge-igual" : pct > 0 ? "rel-badge-sobe" : "rel-badge-desce"}`}>
      {igual ? "=" : pct > 0 ? "▲" : "▼"} {Math.abs(pct).toLocaleString("pt-BR")}%
    </span>
  );
}

// Cartão que leva à tela de onde vem o número (`para` = endereço, ex.: "relatorios/ruptura").
function Cartao({ rotulo, dica, valor, sub, classe, para, onIr }) {
  const link = para ? { href: `#/${para}`, onClick: (e) => { e.preventDefault(); onIr?.(para); } } : {};
  const Tag = para ? "a" : "div";
  return (
    <Tag className={`rel-card${para ? " rel-card-link" : ""}`} {...link}>
      <span className="rel-card-rotulo"><Dica texto={dica}>{rotulo}</Dica></span>
      <strong className={`rel-card-valor ${classe || ""}`}>{valor}</strong>
      <span className="rel-card-sub">{sub}</span>
    </Tag>
  );
}

// Quadro que começa fechado: só o título. Clicar no título abre os 5 primeiros; "Ver tudo" abre o relatório.
function Quadro({ titulo, para, onIr, vazio, children }) {
  const [aberto, setAberto] = useState(false);
  return (
    <section className={`alerta-secao${aberto ? " aberta" : ""}`}>
      <div className="alerta-cabeca">
        <button type="button" className="alerta-titulo" onClick={() => setAberto(!aberto)} aria-expanded={aberto}>
          <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="alerta-seta"><path d="M7 4l6 6-6 6" /></svg>
          <span>{titulo}</span>
        </button>
        <a href={`#/${para}`} className="rel-voltar" onClick={(e) => { e.preventDefault(); onIr?.(para); }}>Ver tudo →</a>
      </div>
      {aberto && (
        <div className="alerta-corpo">
          {vazio ? <div className="painel-vazio">{vazio}</div> : (
            <div className="table-responsive"><Table size="sm" className="rel-tabela align-middle">{children}</Table></div>
          )}
        </div>
      )}
    </section>
  );
}

// Tela inicial dos gestores: um resumo por função. Cada pessoa só vê o que as permissões dela liberam.
export default function Painel({ eu, empresa, versao, fixa, onMenu, onIr }) {
  const { resultado: p, carregando, erro, tentar } = useConsulta((sinal) => api.painel(sinal), [versao, empresa]);
  const v = p?.vendas;
  const par = p?.estoque_parado;
  const rup = p?.ruptura;
  const origemVendas = p?.produtos ? "relatorios/produtos" : p?.vendedores ? "relatorios/vendedores" : null; // de onde vem o faturamento
  const vazio = p && !v && !p.alertas && !p.produtos && !p.vendedores && !par && !rup;

  return (
    <CascaTela titulo="Painel" ajuda="painel" subtitulo={v ? `Resumo de ${nomeMes(v.mes)}` : "Resumo do negócio"} eu={eu} fixa={fixa} onMenu={onMenu} onIr={onIr}>
      {erro && (
        <Alert variant="danger" className="d-flex justify-content-between align-items-center gap-3">
          <span>{erro}</span>
          <Button size="sm" variant="outline-danger" onClick={tentar}>Tentar de novo</Button>
        </Alert>
      )}
      {!p && carregando && <div className="d-flex justify-content-center py-5"><Spinner /></div>}
      {vazio && <Alert variant="light" className="border text-center py-4">Ainda não há dados para mostrar. Use “Atualizar agora” no menu.</Alert>}
      {p && (
        <>
          <div className="rel-cards">
            {v?.faturamento != null && (
              <Cartao rotulo="Faturamento" dica="Vendido no mês, só pedidos faturados." para={origemVendas} onIr={onIr} valor={dinheiro(v.faturamento)}
                sub={<>{v.variacao_faturamento != null ? <Variacao pct={v.variacao_faturamento} /> : null} vs. {nomeMes(v.mes_anterior)}</>} />
            )}
            {v?.lucro != null && (
              <Cartao rotulo="Lucro" dica="Faturamento − custo." para={origemVendas} onIr={onIr} classe="rel-card-lucro" valor={dinheiro(v.lucro)}
                sub={<>{v.variacao_lucro != null ? <Variacao pct={v.variacao_lucro} /> : null} vs. {nomeMes(v.mes_anterior)}</>} />
            )}
            {p.alertas && (
              <Cartao rotulo="Alertas" dica="Ruptura, produtos sem preço e sem custo." para="alertas" onIr={onIr} classe={p.alertas.total ? "painel-alerta" : ""}
                valor={p.alertas.total.toLocaleString("pt-BR")} sub={p.alertas.total ? "precisam de atenção" : "tudo em ordem"} />
            )}
            {rup && (
              <Cartao rotulo="Produtos zerados" dica="Vendem todo mês e não têm estoque disponível." para="relatorios/ruptura" onIr={onIr} classe="painel-alerta"
                valor={rup.totais.zerados.toLocaleString("pt-BR")} sub={`${rup.totais.baixos.toLocaleString("pt-BR")} com estoque baixo`} />
            )}
            {par && (
              <Cartao rotulo={par.totais.valor_parado != null ? "Dinheiro parado" : "Produtos parados"}
                dica={`Estoque sem venda há ${par.janela} meses.`} para="relatorios/estoque-parado" onIr={onIr}
                valor={par.totais.valor_parado != null ? dinheiro(par.totais.valor_parado) : par.totais.produtos.toLocaleString("pt-BR")}
                sub={`${par.totais.produtos.toLocaleString("pt-BR")} produtos sem venda há ${par.janela} meses`} />
            )}
          </div>

          <div className="painel-grade">
            {p.produtos && (
              <Quadro titulo="Produtos que mais venderam" para="relatorios/produtos" onIr={onIr} vazio={p.produtos.itens.length ? null : "Sem vendas no mês."}>
                <thead><tr><th className="c-pos">#</th><th>Produto</th><th className="num">Qtd.</th>{p.produtos.itens[0]?.valor != null && <th className="num">Vendido</th>}</tr></thead>
                <tbody>{p.produtos.itens.map((i) => (
                  <tr key={i.produto_id}><td>{i.posicao}º</td><td>{i.nome ?? `Produto ${i.produto_id}`}</td>
                    <td className="num fw-semibold">{quantidade(i.quantidade)}</td>{i.valor != null && <td className="num">{dinheiro(i.valor)}</td>}</tr>
                ))}</tbody>
              </Quadro>
            )}
            {p.vendedores && (
              <Quadro titulo="Vendedores" para="relatorios/vendedores" onIr={onIr} vazio={p.vendedores.itens.length ? null : "Sem vendas no mês."}>
                <thead><tr><th className="c-pos">#</th><th>Vendedor</th><th className="num">Pedidos</th>{p.vendedores.itens[0]?.valor != null && <th className="num">Vendido</th>}</tr></thead>
                <tbody>{p.vendedores.itens.map((i) => (
                  <tr key={i.vendedor_id}><td>{i.posicao}º</td><td>{i.nome}</td><td className="num">{quantidade(i.pedidos)}</td>
                    {i.valor != null && <td className="num fw-semibold">{dinheiro(i.valor)}</td>}</tr>
                ))}</tbody>
              </Quadro>
            )}
            {rup && (
              <Quadro titulo="Ruptura: o que falta" para="relatorios/ruptura" onIr={onIr} vazio={rup.itens.length ? null : "Nada em ruptura. 🎉"}>
                <thead><tr><th className="c-sit">Situação</th><th>Produto</th><th className="num"><Dica texto="Média mensal dos últimos 3 meses.">Giro/mês</Dica></th><th className="num"><Dica texto="Quantos dias o estoque dura no ritmo atual.">Dura (dias)</Dica></th></tr></thead>
                <tbody>{rup.itens.map((i) => (
                  <tr key={i.produto_id}>
                    <td><span className={`rel-badge ${i.situacao === "zerado" ? "rel-badge-desce" : "rel-badge-aviso"}`}>{i.situacao === "zerado" ? "Zerado" : "Baixo"}</span></td>
                    <td>{i.nome}</td><td className="num">{quantidade(i.giro_mensal)}</td><td className="num">{i.cobertura_dias == null ? "—" : quantidade(i.cobertura_dias)}</td>
                  </tr>
                ))}</tbody>
              </Quadro>
            )}
            {par && (
              <Quadro titulo="Estoque parado" para="relatorios/estoque-parado" onIr={onIr} vazio={par.itens.length ? null : "Nada parado. 🎉"}>
                <thead><tr><th>Produto</th><th className="num">Estoque</th>{par.itens[0]?.valor_parado != null && <th className="num">Valor parado</th>}</tr></thead>
                <tbody>{par.itens.map((i) => (
                  <tr key={i.produto_id}><td>{i.nome}</td><td className="num">{quantidade(i.estoque_total)}</td>
                    {i.valor_parado != null && <td className="num rel-col-lucro">{dinheiro(i.valor_parado)}</td>}</tr>
                ))}</tbody>
              </Quadro>
            )}
          </div>
        </>
      )}
    </CascaTela>
  );
}
