import { useState } from "react";
import { Alert, Button, Card, Container, Form } from "react-bootstrap";
import { supabase } from "../lib/supabase";

export default function Login() {
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function entrar(e) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    const { error } = await supabase.auth.signInWithPassword({ email, password: senha });
    setEnviando(false);
    if (error) setErro("E-mail ou senha incorretos.");
  }

  return (
    <Container className="d-flex flex-column align-items-center py-5">
      <div className="navbar-marca rounded-4 px-4 py-3 mb-4 d-flex align-items-center gap-3">
        <img src="/images/logo.png" alt="Auto & Auto" className="logo-mark" />
        <span className="brand-nome text-white">Catálogo Interno</span>
      </div>

      <Card className="login-caixa w-100">
        <Card.Body className="p-4">
          <h1 className="h5 fw-bold mb-3">Entrar</h1>
          <Form onSubmit={entrar}>
            <Form.Group className="mb-3">
              <Form.Label>E-mail</Form.Label>
              <Form.Control type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus />
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Senha</Form.Label>
              <Form.Control type="password" value={senha} onChange={(e) => setSenha(e.target.value)} required />
            </Form.Group>
            {erro && <Alert variant="danger" className="py-2">{erro}</Alert>}
            <Button type="submit" className="w-100" disabled={enviando}>
              {enviando ? "Entrando..." : "Entrar"}
            </Button>
          </Form>
        </Card.Body>
      </Card>
    </Container>
  );
}
