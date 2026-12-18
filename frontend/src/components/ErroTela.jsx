import { Component } from "react";
import { Alert, Button, Container } from "react-bootstrap";

export default class ErroTela extends Component {
  state = { erro: false };

  static getDerivedStateFromError() {
    return { erro: true };
  }

  componentDidCatch(erro) {
    console.error("Erro na tela:", erro);
  }

  render() {
    if (!this.state.erro) return this.props.children;
    return (
      <Container className="py-5" style={{ maxWidth: 520 }}>
        <Alert variant="danger">
          <p className="mb-3">Algo deu errado na tela. Recarregue a página para continuar.</p>
          <Button variant="outline-danger" size="sm" onClick={() => window.location.reload()}>
            Recarregar
          </Button>
        </Alert>
      </Container>
    );
  }
}
