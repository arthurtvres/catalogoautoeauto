import { Card } from "react-bootstrap";
import Foto from "./Foto";
import Loja from "./Loja";

export default function ProdutoCard({ produto, onClick }) {
  const aoTeclar = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onClick(); } };
  return (
    <Card className="produto-card h-100" onClick={onClick} onKeyDown={aoTeclar} role="button" tabIndex={0}>
      <div className="ratio ratio-4x3 produto-img-wrap">
        <div className="produto-img-inner">
          <Foto url={produto.foto_url} personalizada={produto.foto_personalizada} alt={produto.nome} />
        </div>
      </div>

      <Card.Body className="d-flex flex-column">
        <Card.Title as="h3" className="produto-nome mb-0" title={produto.nome}>{produto.nome}</Card.Title>

        <div className="produto-codigos">
          <span className="cod-prod">Cód. Prod. <strong>{produto.cod_produto}</strong></span>
          <span>Cód. Int. <strong>{produto.cod_interno}</strong>{produto.marca && <> · <span className="produto-marca">{produto.marca}</span></>}</span>
        </div>

        <div className={`produto-lojas${produto.maraba ? " duas" : ""}`}>
          <Loja nome="Imperatriz" dados={produto.imperatriz} unidade={produto.unidade} />
          {produto.maraba && <Loja nome="Marabá" dados={produto.maraba} unidade={produto.unidade} />}
        </div>
        <div className="produto-ver">Ver detalhes ›</div>
      </Card.Body>
    </Card>
  );
}
