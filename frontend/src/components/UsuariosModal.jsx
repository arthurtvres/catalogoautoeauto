import { useEffect, useState } from "react";
import { Alert, Badge, Button, Form, Modal, Spinner, Table } from "react-bootstrap";
import { api } from "../lib/api";
import { PAPEL, gerarSenha } from "../lib/formatar";

const VAZIO = { nome: "", email: "", senha: "", papel: "vendedor", leve: false };
const COM_LEVE = ["autoeauto", "autoleve"];

export default function UsuariosModal({ eu, onFechar }) {
  const souAdmin = eu.papel === "admin";
  const [lista, setLista] = useState(null);
  const [erro, setErro] = useState("");
  const [form, setForm] = useState(VAZIO);
  const [criando, setCriando] = useState(false);
  const [criado, setCriado] = useState(null); // dados para passar ao novo usuário
  const [trocando, setTrocando] = useState(null); // { id, senha }
  const [ocupado, setOcupado] = useState(""); // id do usuário em andamento

  function carregar() {
    api.usuarios().then(setLista).catch((e) => setErro(e.message));
  }
  useEffect(carregar, []);

  async function cadastrar(e) {
    e.preventDefault();
    setErro("");
    setCriado(null);
    setCriando(true);
    try {
      const { leve, ...dados } = form;
      // só o admin libera empresa; o comprador cadastra sempre só com a Auto e Auto
      const novo = await api.criarUsuario(souAdmin ? { ...dados, empresas: leve ? COM_LEVE : ["autoeauto"] } : dados);
      setCriado({ email: novo.email, senha: form.senha, papel: novo.papel });
      setForm({ ...VAZIO, papel: form.papel });
      carregar();
    } catch (e2) {
      setErro(e2.message);
    } finally {
      setCriando(false);
    }
  }

  async function mudar(u, dados) {
    setErro("");
    setOcupado(u.id);
    try {
      const novo = await api.atualizarUsuario(u.id, dados);
      setLista((l) => l.map((x) => (x.id === novo.id ? novo : x)));
    } catch (e) {
      setErro(e.message);
    } finally {
      setOcupado("");
    }
  }

  async function salvarSenha(u) {
    setErro("");
    setOcupado(u.id);
    try {
      await api.trocarSenha(u.id, trocando.senha);
      setCriado({ email: u.email, senha: trocando.senha, papel: u.papel, troca: true });
      setTrocando(null);
    } catch (e) {
      setErro(e.message);
    } finally {
      setOcupado("");
    }
  }

  const copiar = (c) => navigator.clipboard?.writeText(`E-mail: ${c.email}\nSenha: ${c.senha}`);

  return (
    <Modal show onHide={onFechar} size="lg" centered scrollable>
      <Modal.Header closeButton>
        <Modal.Title as="h2" className="h5 fw-bold">Usuários</Modal.Title>
      </Modal.Header>
      <Modal.Body>
        {erro && <Alert variant="danger" className="py-2" dismissible onClose={() => setErro("")}>{erro}</Alert>}

        {criado && (
          <Alert variant="success" className="py-2" dismissible onClose={() => setCriado(null)}>
            <div className="fw-semibold mb-1">{criado.troca ? "Senha trocada." : "Usuário cadastrado."} Passe estes dados para ele:</div>
            <div>E-mail: <strong>{criado.email}</strong></div>
            <div>Senha: <strong className="user-select-all">{criado.senha}</strong></div>
            <Button size="sm" variant="outline-success" className="mt-2" onClick={() => copiar(criado)}>Copiar</Button>
            <div className="small text-secondary mt-1">A senha não aparece de novo depois que você fechar este aviso.</div>
          </Alert>
        )}

        <Form onSubmit={cadastrar} className="border rounded p-3 mb-4 bg-light">
          <h3 className="h6 fw-bold mb-3">Cadastrar {souAdmin ? "usuário" : "vendedor"}</h3>
          <div className="row g-2">
            <div className="col-md-6">
              <Form.Control placeholder="Nome" value={form.nome} maxLength={80} required
                onChange={(e) => setForm({ ...form, nome: e.target.value })} />
            </div>
            <div className="col-md-6">
              <Form.Control type="email" placeholder="E-mail" value={form.email} maxLength={120} required
                onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </div>
            <div className="col-md-6">
              <div className="d-flex gap-2">
                <Form.Control placeholder="Senha (mín. 8)" value={form.senha} minLength={8} maxLength={72} required
                  autoComplete="new-password" onChange={(e) => setForm({ ...form, senha: e.target.value })} />
                <Button variant="outline-secondary" type="button" onClick={() => setForm({ ...form, senha: gerarSenha() })}>
                  Gerar
                </Button>
              </div>
            </div>
            <div className="col-md-3">
              {souAdmin ? (
                <Form.Select value={form.papel} onChange={(e) => setForm({ ...form, papel: e.target.value })} aria-label="Tipo">
                  <option value="vendedor">Vendedor</option>
                  <option value="comprador">Comprador</option>
                </Form.Select>
              ) : (
                <Form.Control value="Vendedor" disabled aria-label="Tipo" />
              )}
            </div>
            {souAdmin && (
              <div className="col-12">
                <Form.Check type="checkbox" id="novo-leve" label="Também pode ver a AutoLeve" checked={form.leve}
                  onChange={(e) => setForm({ ...form, leve: e.target.checked })} />
              </div>
            )}
            <div className="col-md-3 d-grid">
              <Button type="submit" variant="danger" disabled={criando}>
                {criando ? "Cadastrando..." : "Cadastrar"}
              </Button>
            </div>
          </div>
        </Form>

        {lista === null && !erro && <div className="text-center py-3"><Spinner /></div>}
        {lista && (
          <Table responsive hover size="sm" className="align-middle mb-0">
            <thead>
              <tr><th>Nome</th><th>E-mail</th><th>Tipo</th>{souAdmin && <th>AutoLeve</th>}<th>Situação</th><th /></tr>
            </thead>
            <tbody>
              {lista.map((u) => {
                const eleMesmo = u.id === eu.id;
                return [
                  <tr key={u.id}>
                    <td className="fw-semibold">{u.nome}{eleMesmo && <span className="text-secondary fw-normal"> (você)</span>}</td>
                    <td className="small">{u.email}</td>
                    <td>
                      {souAdmin && !eleMesmo ? (
                        <Form.Select size="sm" value={u.papel} disabled={ocupado === u.id} aria-label="Tipo"
                          onChange={(e) => mudar(u, { papel: e.target.value })}>
                          <option value="vendedor">Vendedor</option>
                          <option value="comprador">Comprador</option>
                        </Form.Select>
                      ) : (
                        PAPEL[u.papel]
                      )}
                    </td>
                    {souAdmin && (
                      <td>
                        {u.papel === "admin" ? (
                          <span className="small text-secondary">sempre</span>
                        ) : (
                          <Form.Check type="switch" id={`leve-${u.id}`} aria-label={`AutoLeve para ${u.nome}`}
                            checked={u.empresas.includes("autoleve")} disabled={ocupado === u.id}
                            onChange={(e) => mudar(u, { empresas: e.target.checked ? COM_LEVE : ["autoeauto"] })} />
                        )}
                      </td>
                    )}
                    <td>{u.ativo ? <Badge bg="success">Ativo</Badge> : <Badge bg="secondary">Desativado</Badge>}</td>
                    <td className="text-end text-nowrap">
                      <Button size="sm" variant="link" disabled={ocupado === u.id}
                        onClick={() => setTrocando(trocando?.id === u.id ? null : { id: u.id, senha: "" })}>
                        Trocar senha
                      </Button>
                      {!eleMesmo && (
                        <Button size="sm" variant={u.ativo ? "outline-danger" : "outline-success"} disabled={ocupado === u.id}
                          onClick={() => mudar(u, { ativo: !u.ativo })}>
                          {u.ativo ? "Desativar" : "Ativar"}
                        </Button>
                      )}
                    </td>
                  </tr>,
                  trocando?.id === u.id && (
                    <tr key={`${u.id}-senha`}>
                      <td colSpan={6} className="bg-light">
                        <div className="d-flex gap-2 align-items-center flex-wrap">
                          <span className="small">Nova senha de <strong>{u.nome}</strong>:</span>
                          <Form.Control size="sm" style={{ maxWidth: 220 }} value={trocando.senha} minLength={8} maxLength={72}
                            autoComplete="new-password" onChange={(e) => setTrocando({ ...trocando, senha: e.target.value })} />
                          <Button size="sm" variant="outline-secondary" onClick={() => setTrocando({ ...trocando, senha: gerarSenha() })}>Gerar</Button>
                          <Button size="sm" variant="danger" disabled={trocando.senha.length < 8 || ocupado === u.id} onClick={() => salvarSenha(u)}>Salvar</Button>
                          <Button size="sm" variant="link" className="text-secondary" onClick={() => setTrocando(null)}>Cancelar</Button>
                        </div>
                      </td>
                    </tr>
                  ),
                ];
              })}
            </tbody>
          </Table>
        )}
      </Modal.Body>
    </Modal>
  );
}
