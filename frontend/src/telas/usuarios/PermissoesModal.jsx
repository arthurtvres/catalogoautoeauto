import { useEffect, useState } from "react";
import { Alert, Button, Form, Modal, Spinner } from "react-bootstrap";
import { api } from "../../lib/api";
import { PAPEL } from "../../lib/formatar";

// Só o admin abre: escolhe o que esse usuário pode usar (além do padrão da função dele).
export default function PermissoesModal({ usuario, onFechar, onSalvo }) {
  const [catalogo, setCatalogo] = useState(null);
  const [marcadas, setMarcadas] = useState(() => new Set(usuario.permissoes));
  const [salvando, setSalvando] = useState(false);
  const [erro, setErro] = useState("");

  useEffect(() => {
    api.catalogoPermissoes().then(setCatalogo).catch((e) => setErro(e.message));
  }, []);

  const alternar = (chave) => setMarcadas((m) => {
    const n = new Set(m);
    if (n.has(chave)) n.delete(chave); else n.add(chave);
    return n;
  });

  async function enviar(lista) {
    setSalvando(true);
    setErro("");
    try {
      onSalvo(await api.definirPermissoes(usuario.id, lista));
    } catch (e) {
      setErro(e.message);
      setSalvando(false);
    }
  }

  const grupos = catalogo ? [...new Set(catalogo.map((c) => c.grupo))] : [];
  const padrao = catalogo ? catalogo.filter((c) => c.padrao_de.includes(usuario.papel)).map((c) => c.chave) : [];

  return (
    <Modal show onHide={salvando ? undefined : onFechar} centered>
      <Modal.Header closeButton={!salvando}>
        <Modal.Title as="h2" className="h5 mb-0">
          Permissões de {usuario.nome}
          <div className="small fw-normal text-secondary">Função: {PAPEL[usuario.papel]}</div>
        </Modal.Title>
      </Modal.Header>
      <Modal.Body>
        {!catalogo && !erro && <div className="d-flex justify-content-center py-4"><Spinner /></div>}
        {erro && <Alert variant="danger" className="py-2">{erro}</Alert>}
        {catalogo && grupos.map((g) => (
          <fieldset key={g} className="mb-3">
            <legend className="rotulo-campo">{g}</legend>
            {catalogo.filter((c) => c.grupo === g).map((c) => (
              <Form.Check key={c.chave} type="checkbox" id={`perm-${c.chave}`} className="mb-1"
                label={<>{c.texto}{padrao.includes(c.chave) && <span className="text-secondary small"> · padrão da função</span>}</>}
                checked={marcadas.has(c.chave)} disabled={salvando} onChange={() => alternar(c.chave)} />
            ))}
          </fieldset>
        ))}
        {catalogo && <p className="small text-secondary mb-0">Valem para as duas empresas. A pessoa vê a mudança ao recarregar a página.</p>}
      </Modal.Body>
      <Modal.Footer className="justify-content-between">
        <Button variant="link" className="px-0" disabled={salvando || !catalogo || !usuario.personalizadas} onClick={() => enviar(null)}>
          Restaurar padrão da função
        </Button>
        <div className="d-flex gap-2">
          <Button variant="outline-secondary" disabled={salvando} onClick={onFechar}>Cancelar</Button>
          <Button variant="primary" disabled={salvando || !catalogo} onClick={() => enviar([...marcadas])}>
            {salvando ? "Salvando..." : "Salvar"}
          </Button>
        </div>
      </Modal.Footer>
    </Modal>
  );
}
