import { Alert, Button, Container } from "react-bootstrap";
import { supabase } from "../lib/supabase";

// Fez login, mas o e-mail não tem acesso liberado (sem cadastro ou desativado) ou a API falhou.
export default function AcessoNegado({ mensagem, onTentar }) {
  return (
    <Container className="py-5" style={{ maxWidth: 520 }}>
      <Alert variant={onTentar ? "danger" : "warning"}>
        <p className="mb-3">{mensagem}</p>
        <div className="d-flex gap-2">
          {onTentar && <Button size="sm" variant="outline-danger" onClick={onTentar}>Tentar de novo</Button>}
          <Button size="sm" variant="outline-secondary" onClick={() => supabase.auth.signOut()}>Sair</Button>
        </div>
      </Alert>
    </Container>
  );
}
