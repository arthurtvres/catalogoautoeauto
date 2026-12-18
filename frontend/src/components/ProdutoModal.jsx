import { Modal, Table } from "react-bootstrap";
import Foto from "./Foto";
import Loja from "./Loja";
import { quantidade } from "../lib/formatar";

function Linha({ rotulo, valor }) {
  if (valor === null || valor === undefined || valor === "") return null;
  return (
    <tr>
      <th className="text-secondary fw-normal" style={{ width: 150 }}>{rotulo}</th>
      <td className="fw-semibold">{valor}</td>
    </tr>
  );
}

export default function ProdutoModal({ produto, onFechar }) {
  if (!produto) return null;
  const categoria = [produto.categoria, produto.grupo].filter(Boolean).join(" › ");

  return (
    <Modal show onHide={onFechar} size="lg" centered>
      <Modal.Header closeButton>
        <Modal.Title as="h2" className="h5 fw-bold">{produto.nome}</Modal.Title>
      </Modal.Header>
      <Modal.Body>
        <div className="row g-3">
          <div className="col-md-5">
            <div className="ratio ratio-1x1 produto-img-wrap border rounded">
              <div className="produto-img-inner">
                <Foto url={produto.foto_url} alt={produto.nome} />
              </div>
            </div>
          </div>
          <div className="col-md-7">
            <div className="row g-2 mb-3">
              <div className="col-6"><Loja nome="Imperatriz" dados={produto.imperatriz} unidade={produto.unidade} /></div>
              <div className="col-6"><Loja nome="Marabá" dados={produto.maraba} unidade={produto.unidade} /></div>
            </div>
            <Table size="sm" borderless className="mb-0">
              <tbody>
                <Linha rotulo="Cód. interno" valor={produto.cod_interno} />
                <Linha rotulo="Cód. produto" valor={produto.cod_produto} />
                <Linha rotulo="Cód. barras" valor={produto.codigo_barras} />
                <Linha rotulo="Marca" valor={produto.marca} />
                <Linha rotulo="Categoria" valor={categoria} />
                <Linha rotulo="Aplicação" valor={produto.aplicacao} />
                <Linha rotulo="Ref. montadora" valor={produto.ref_montadora} />
                <Linha rotulo="Unidade" valor={produto.unidade} />
                <Linha rotulo="Qtd. embalagem" valor={produto.qtd_embalagem ? quantidade(produto.qtd_embalagem) : null} />
              </tbody>
            </Table>
          </div>
        </div>
      </Modal.Body>
    </Modal>
  );
}
