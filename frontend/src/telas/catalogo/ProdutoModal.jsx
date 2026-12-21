import { useEffect, useRef, useState } from "react";
import { Alert, Button, Form, Modal, Spinner } from "react-bootstrap";
import Foto from "./Foto";
import Loja from "./Loja";
import { api } from "../../lib/api";
import { dataBR, dinheiroPreciso, pode, quantidade } from "../../lib/formatar";
import { prepararFoto } from "../../lib/imagem";

function Dado({ rotulo, valor }) {
  if (valor === null || valor === undefined || valor === "") return null;
  return (
    <div className="pm-dado">
      <dt>{rotulo}</dt>
      <dd>{valor}</dd>
    </div>
  );
}

const CAMPOS = ["nome", "aplicacao", "marca", "ref_montadora"];
const doProduto = (p) => ({
  nome: p.nome ?? "",
  aplicacao: p.aplicacao ?? "",
  marca: p.marca ?? "",
  ref_montadora: p.ref_montadora ?? "",
});

export default function ProdutoModal({ produto, eu, onFechar, onAtualizado }) {
  const [editando, setEditando] = useState(false);
  const [form, setForm] = useState(doProduto({}));
  const [salvando, setSalvando] = useState(false);
  const [enviandoFoto, setEnviandoFoto] = useState(false);
  const [erro, setErro] = useState("");
  const arquivoRef = useRef(null);
  const podeEditar = pode(eu, "editar_produtos");

  // Abriu outro produto: sai do modo edição.
  useEffect(() => {
    setEditando(false);
    setErro("");
  }, [produto?.id]);

  if (!produto) return null;
  const categoria = [produto.categoria, produto.grupo].filter(Boolean).join(" › ");
  const ocupado = salvando || enviandoFoto;

  function comecarEdicao() {
    setForm(doProduto(produto));
    setErro("");
    setEditando(true);
  }

  async function salvar() {
    const antes = doProduto(produto);
    const mudou = Object.fromEntries(CAMPOS.filter((c) => form[c].trim() !== antes[c].trim()).map((c) => [c, form[c]]));
    if (Object.keys(mudou).length === 0) {
      setEditando(false);
      return;
    }
    setSalvando(true);
    setErro("");
    try {
      onAtualizado(await api.editarProduto(produto.id, mudou));
      setEditando(false);
    } catch (e) {
      setErro(e.message);
    } finally {
      setSalvando(false);
    }
  }

  async function trocarFoto(e) {
    const arquivo = e.target.files?.[0];
    e.target.value = ""; // permite escolher o mesmo arquivo de novo
    if (!arquivo) return;
    setEnviandoFoto(true);
    setErro("");
    try {
      const jpeg = await prepararFoto(arquivo);
      onAtualizado(await api.enviarFoto(produto.id, jpeg));
    } catch (err) {
      setErro(err.message);
    } finally {
      setEnviandoFoto(false);
    }
  }

  async function fotoOriginal() {
    if (!window.confirm("Voltar para a foto original deste produto?")) return;
    setEnviandoFoto(true);
    setErro("");
    try {
      onAtualizado(await api.removerFoto(produto.id));
    } catch (err) {
      setErro(err.message);
    } finally {
      setEnviandoFoto(false);
    }
  }

  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm({ ...form, [nome]: e.target.value }),
    disabled: salvando,
  });

  return (
    <Modal show onHide={ocupado ? undefined : onFechar} size="lg" centered>
      <Modal.Header closeButton={!ocupado}>
        <div className="pm-titulo">
          <Modal.Title as="h2">{produto.nome}</Modal.Title>
          <div className="pm-chips">
            {produto.cod_produto && <span className="pm-chip pm-chip-cod">Cód. {produto.cod_produto}</span>}
            {produto.marca && !editando && <span className="pm-chip">{produto.marca}</span>}
            {categoria && <span className="pm-chip">{categoria}</span>}
          </div>
        </div>
      </Modal.Header>
      <Modal.Body>
        {erro && <Alert variant="danger" className="py-2">{erro}</Alert>}
        <div className="row g-3">
          <div className="col-md-5">
            <div className="ratio ratio-1x1 produto-img-wrap border rounded">
              <div className="produto-img-inner">
                <Foto url={produto.foto_url} personalizada={produto.foto_personalizada} alt={produto.nome} />
              </div>
            </div>
            {editando && (
              <div className="d-flex flex-wrap align-items-center gap-2 mt-2">
                <input ref={arquivoRef} type="file" accept="image/*" hidden onChange={trocarFoto} />
                <Button size="sm" variant="outline-secondary" disabled={ocupado} onClick={() => arquivoRef.current?.click()}>
                  Trocar foto
                </Button>
                {produto.foto_personalizada && (
                  <Button size="sm" variant="link" className="text-secondary" disabled={ocupado} onClick={fotoOriginal}>
                    Usar a foto original
                  </Button>
                )}
                {enviandoFoto && <Spinner size="sm" />}
              </div>
            )}
          </div>
          <div className="col-md-7">
            <div className="row g-2 mb-3">
              <div className={produto.maraba ? "col-6" : "col-12"}><Loja nome="Imperatriz" dados={produto.imperatriz} unidade={produto.unidade} /></div>
              {produto.maraba && <div className="col-6"><Loja nome="Marabá" dados={produto.maraba} unidade={produto.unidade} /></div>}
            </div>

            {podeEditar && (
              <div className="pm-compra" data-testid="ultima-compra">
                {produto.ultima_compra ? (
                  <>
                    <div>
                      <span className="pm-compra-rotulo">Custo da última compra</span>
                      <strong className="pm-compra-valor">{dinheiroPreciso(produto.ultima_compra.valor)}{produto.unidade && <small> / {produto.unidade}</small>}</strong>
                    </div>
                    <div>
                      <span className="pm-compra-rotulo">Comprado em</span>
                      <strong className="pm-compra-data">{dataBR(produto.ultima_compra.data)}</strong>
                    </div>
                  </>
                ) : (
                  <div>
                    <span className="pm-compra-rotulo">Custo da última compra</span>
                    <span className="text-secondary">sem compra registrada</span>
                  </div>
                )}
              </div>
            )}

            {editando && (
              <Form className="mb-3" onSubmit={(e) => { e.preventDefault(); salvar(); }}>
                <Form.Group className="mb-2">
                  <Form.Label className="small text-secondary mb-1">Nome</Form.Label>
                  <Form.Control {...campo("nome")} maxLength={255} />
                </Form.Group>
                <Form.Group className="mb-2">
                  <Form.Label className="small text-secondary mb-1">Aplicação / descrição</Form.Label>
                  <Form.Control as="textarea" rows={3} {...campo("aplicacao")} maxLength={1000} />
                </Form.Group>
                <div className="row g-2">
                  <Form.Group className="col-6">
                    <Form.Label className="small text-secondary mb-1">Marca</Form.Label>
                    <Form.Control {...campo("marca")} maxLength={80} />
                  </Form.Group>
                  <Form.Group className="col-6">
                    <Form.Label className="small text-secondary mb-1">Ref. montadora</Form.Label>
                    <Form.Control {...campo("ref_montadora")} maxLength={300} />
                  </Form.Group>
                </div>
                <p className="small text-secondary mt-2 mb-0">
                  Preço, estoque e códigos vêm do sistema e não mudam aqui. O que você editar
                  não é desfeito pela atualização diária.
                </p>
              </Form>
            )}

          </div>
        </div>

        <dl className="pm-dados">
          <Dado rotulo="Cód. interno" valor={produto.cod_interno} />
          <Dado rotulo="Cód. barras" valor={produto.codigo_barras} />
          <Dado rotulo="Unidade" valor={produto.unidade} />
          <Dado rotulo="Qtd. embalagem" valor={produto.qtd_embalagem ? quantidade(produto.qtd_embalagem) : null} />
          {!editando && <Dado rotulo="Ref. montadora" valor={produto.ref_montadora} />}
        </dl>
        {!editando && produto.aplicacao && (
          <div className="pm-aplicacao">
            <span>Aplicação</span>
            <p>{produto.aplicacao}</p>
          </div>
        )}
      </Modal.Body>

      {podeEditar && (
        <Modal.Footer>
          {editando ? (
            <>
              <Button variant="outline-secondary" disabled={ocupado} onClick={() => setEditando(false)}>Cancelar</Button>
              <Button variant="danger" disabled={ocupado} onClick={salvar}>
                {salvando ? "Salvando..." : "Salvar"}
              </Button>
            </>
          ) : (
            <Button variant="outline-danger" onClick={comecarEdicao}>Editar produto</Button>
          )}
        </Modal.Footer>
      )}
    </Modal>
  );
}
