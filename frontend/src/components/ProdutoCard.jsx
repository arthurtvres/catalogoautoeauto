import { Badge, Card } from "react-bootstrap";
import Foto from "./Foto";
import Loja from "./Loja";

export default function ProdutoCard({ produto, onClick }) {
  return (
    <Card className="produto-card h-100 border" onClick={onClick} role="button">
      <div className="ratio ratio-4x3 produto-img-wrap">
        <div className="produto-img-inner">
          <Foto url={produto.foto_url} personalizada={produto.foto_personalizada} alt={produto.nome} />
        </div>
      </div>

      <Card.Body className="d-flex flex-column gap-2 p-3">
        <Card.Title as="h3" className="fw-semibold mb-0" style={{ fontSize: 15, lineHeight: 1.35 }}>
          {produto.nome}
        </Card.Title>

        <div className="d-flex flex-wrap gap-1">
          <Badge bg="danger-subtle" text="danger-emphasis" className="border border-danger-subtle fw-normal">
            Cód. Prod.: <strong>{produto.cod_produto}</strong>
          </Badge>
          <Badge bg="light" text="dark" className="border fw-normal">
            Cód. Int.: <strong>{produto.cod_interno}</strong>
          </Badge>
          {produto.marca && (
            <Badge bg="light" text="dark" className="border fw-normal">{produto.marca}</Badge>
          )}
        </div>

        <div className="row g-2 mt-auto">
          <div className={produto.maraba ? "col-6" : "col-12"}><Loja nome="Imperatriz" dados={produto.imperatriz} unidade={produto.unidade} /></div>
          {produto.maraba && <div className="col-6"><Loja nome="Marabá" dados={produto.maraba} unidade={produto.unidade} /></div>}
        </div>
      </Card.Body>
    </Card>
  );
}
