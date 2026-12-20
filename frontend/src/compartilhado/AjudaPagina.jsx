import { useState } from "react";
import { Modal } from "react-bootstrap";
import { AJUDA } from "../lib/ajuda";

// Bolinha com "?" ao lado do título da tela: abre um resumo do que a tela oferece.
export default function AjudaPagina({ chave }) {
  const [aberto, setAberto] = useState(false);
  const texto = AJUDA[chave];
  if (!texto) return null;
  return (
    <>
      <button type="button" className="btn-ajuda" onClick={() => setAberto(true)} aria-label={`Ajuda: ${texto.titulo}`} title="O que esta tela oferece">?</button>
      <Modal show={aberto} onHide={() => setAberto(false)} centered size="sm">
        <Modal.Header closeButton><Modal.Title as="h2" className="fs-5">{texto.titulo}</Modal.Title></Modal.Header>
        <Modal.Body>
          <ul className="ajuda-lista">{texto.itens.map((t) => <li key={t}>{t}</li>)}</ul>
        </Modal.Body>
      </Modal>
    </>
  );
}
