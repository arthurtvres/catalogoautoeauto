import { useEffect, useState } from "react";
import { Alert, Badge, Button, Container, Form, Spinner, Table } from "react-bootstrap";
import { api } from "../../lib/api";
import PermissoesModal from "./PermissoesModal";
import AjudaPagina from "../../compartilhado/AjudaPagina";
import UsuarioTopo from "../../compartilhado/UsuarioTopo";
import { EMPRESA, PAPEL, gerarSenha } from "../../lib/formatar";

const VAZIO = { nome: "", email: "", senha: "", papel: "vendedor", empresas: ["autoeauto"] };
const EMPRESAS = ["autoeauto", "autoleve"];
const TIPOS_ADMIN = ["vendedor", "comprador", "geral"];
const TIPOS_GERAL = ["vendedor", "comprador"]; // o acesso geral não cria outro acesso geral

// Marca/desmarca uma empresa mantendo a ordem; nunca deixa a lista vazia.
const alternar = (lista, e) => {
  const nova = lista.includes(e) ? lista.filter((x) => x !== e) : [...lista, e];
  return EMPRESAS.filter((x) => nova.includes(x));
};

export default function Usuarios({ eu, fixa, onMenu }) {
  const souAdmin = eu.papel === "admin" || eu.papel === "geral"; // escolhe tipo e empresas
  const TIPOS = eu.papel === "admin" ? TIPOS_ADMIN : TIPOS_GERAL;
  const [lista, setLista] = useState(null);
  const [erro, setErro] = useState("");
  const [form, setForm] = useState(VAZIO);
  const [criando, setCriando] = useState(false);
  const [novoAberto, setNovoAberto] = useState(false);
  const [criado, setCriado] = useState(null); // dados para passar ao novo usuário
  const [trocando, setTrocando] = useState(null); // { id, senha }
  const [ocupado, setOcupado] = useState(""); // id do usuário em andamento
  const [editando, setEditando] = useState(null); // usuário aberto no modal de permissões (só admin)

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
      if (souAdmin && form.empresas.length === 0) throw new Error("Marque pelo menos uma empresa.");
      // só o admin escolhe empresa; o comprador cadastra sempre só com a Auto e Auto
      const { empresas, ...dados } = form;
      const novo = await api.criarUsuario(souAdmin ? { ...dados, empresas } : dados);
      setCriado({ email: novo.email, senha: form.senha, papel: novo.papel });
      setForm({ ...VAZIO, papel: form.papel });
      setNovoAberto(false);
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
    <div className="app">
      <div className="header-sticky">
        <div className="rel-cabecalho">
          <Container fluid style={{ maxWidth: 1280 }} className="d-flex align-items-center gap-3 flex-wrap">
          {!fixa && (
            <button type="button" className="btn-menu" onClick={onMenu} aria-label="Abrir menu" title="Menu">
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
                <path d="M4 7h16M4 12h16M4 17h16" />
              </svg>
            </button>
          )}
          <div className="flex-grow-1">
            <div className="titulo-linha"><span className="brand-nome">Usuários</span><AjudaPagina chave="usuarios" /></div>
            <small className="opacity-75">Quem acessa o catálogo e o que cada um pode ver</small>
          </div>
          <Button variant="light" className="fw-bold" onClick={() => setNovoAberto((v) => !v)} aria-expanded={novoAberto}>
            {novoAberto ? "Fechar" : `+ Cadastrar ${souAdmin ? "usuário" : "vendedor"}`}
          </Button>
          {fixa && <UsuarioTopo eu={eu} />}
          </Container>
        </div>
      </div>

      <Container fluid style={{ maxWidth: 1280 }} className="py-3">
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

        {novoAberto && (
          <Form onSubmit={cadastrar} className="painel mb-3">
            <h2 className="h6 fw-bold mb-3">Novo {souAdmin ? "usuário" : "vendedor"}</h2>
            <div className="row g-3">
              <div className="col-md-6 col-lg-3">
                <Form.Label className="rotulo-campo">Nome</Form.Label>
                <Form.Control value={form.nome} maxLength={80} required onChange={(e) => setForm({ ...form, nome: e.target.value })} />
              </div>
              <div className="col-md-6 col-lg-3">
                <Form.Label className="rotulo-campo">E-mail</Form.Label>
                <Form.Control type="email" value={form.email} maxLength={120} required onChange={(e) => setForm({ ...form, email: e.target.value })} />
              </div>
              <div className="col-md-6 col-lg-3">
                <Form.Label className="rotulo-campo">Senha (mín. 8)</Form.Label>
                <div className="d-flex gap-2">
                  <Form.Control value={form.senha} minLength={8} maxLength={72} required autoComplete="new-password"
                    onChange={(e) => setForm({ ...form, senha: e.target.value })} />
                  <Button variant="outline-secondary" type="button" onClick={() => setForm({ ...form, senha: gerarSenha() })}>Gerar</Button>
                </div>
              </div>
              {souAdmin && (
                <>
                  <div className="col-md-6 col-lg-3">
                    <div className="rotulo-campo">Função</div>
                    <div className="flags" role="radiogroup" aria-label="Função">
                      {TIPOS.map((t) => (
                        <Form.Check key={t} inline type="radio" name="novo-tipo" id={`novo-tipo-${t}`} label={PAPEL[t]}
                          checked={form.papel === t} onChange={() => setForm({ ...form, papel: t })} />
                      ))}
                    </div>
                  </div>
                  <div className="col-md-6 col-lg-3">
                    <div className="rotulo-campo">Empresas que pode ver</div>
                    <div className="flags" role="group" aria-label="Empresas">
                      {EMPRESAS.map((e) => (
                        <Form.Check key={e} inline type="checkbox" id={`novo-emp-${e}`} label={EMPRESA[e]}
                          checked={form.empresas.includes(e)}
                          onChange={() => setForm({ ...form, empresas: alternar(form.empresas, e) })} />
                      ))}
                    </div>
                  </div>
                </>
              )}
              <div className="col-12 d-flex justify-content-end">
                <Button type="submit" variant="primary" disabled={criando}>{criando ? "Cadastrando..." : "Cadastrar"}</Button>
              </div>
            </div>
          </Form>
        )}

        {lista === null && !erro && <div className="text-center py-5"><Spinner /></div>}
        {lista && (
          <div className="painel p-0">
            <Table responsive hover className="align-middle mb-0 tabela-usuarios">
              <thead>
                <tr><th>Nome</th><th>E-mail</th><th>Função</th>{souAdmin && <th>Empresas</th>}<th>Situação</th><th /></tr>
              </thead>
              <tbody>
                {lista.map((u) => {
                  const eleMesmo = u.id === eu.id;
                  return [
                    <tr key={u.id}>
                      <td className="fw-semibold">
                        {eu.papel === "admin" && u.papel !== "admin" ? (
                          <button type="button" className="usuario-nome-btn" onClick={() => setEditando(u)} title="Escolher o que esta pessoa pode acessar">
                            {u.nome}
                          </button>
                        ) : u.nome}
                        {eleMesmo && <span className="text-secondary fw-normal"> (você)</span>}
                        {u.personalizadas && <Badge bg="info" className="ms-2 fw-normal" title="Permissões diferentes do padrão da função">Personalizado</Badge>}
                      </td>
                      <td>{u.email}</td>
                      <td>
                        {souAdmin && !eleMesmo ? (
                          <div className="flags" role="radiogroup" aria-label={`Função de ${u.nome}`}>
                            {TIPOS.map((t) => (
                              <Form.Check key={t} inline type="radio" name={`tipo-${u.id}`} id={`tipo-${u.id}-${t}`} label={PAPEL[t]}
                                checked={u.papel === t} disabled={ocupado === u.id} onChange={() => mudar(u, { papel: t })} />
                            ))}
                          </div>
                        ) : (
                          PAPEL[u.papel]
                        )}
                      </td>
                      {souAdmin && (
                        <td>
                          {u.papel === "admin" ? (
                            <span className="text-secondary">Todas</span>
                          ) : (
                            <div className="flags" role="group" aria-label={`Empresas de ${u.nome}`}>
                              {EMPRESAS.map((e) => (
                                <Form.Check key={e} inline type="checkbox" id={`emp-${u.id}-${e}`} label={EMPRESA[e]}
                                  checked={u.empresas.includes(e)}
                                  disabled={ocupado === u.id || (u.empresas.length === 1 && u.empresas.includes(e))}
                                  title={u.empresas.length === 1 && u.empresas.includes(e) ? "Precisa ter pelo menos uma empresa" : undefined}
                                  onChange={() => mudar(u, { empresas: alternar(u.empresas, e) })} />
                              ))}
                            </div>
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
                            <Button size="sm" variant="primary" disabled={trocando.senha.length < 8 || ocupado === u.id} onClick={() => salvarSenha(u)}>Salvar</Button>
                            <Button size="sm" variant="link" className="text-secondary" onClick={() => setTrocando(null)}>Cancelar</Button>
                          </div>
                        </td>
                      </tr>
                    ),
                  ];
                })}
              </tbody>
            </Table>
          </div>
        )}
      </Container>
      {editando && (
        <PermissoesModal usuario={editando} onFechar={() => setEditando(null)}
          onSalvo={(novo) => { setLista((l) => l.map((x) => (x.id === novo.id ? novo : x))); setEditando(null); }} />
      )}
    </div>
  );
}
