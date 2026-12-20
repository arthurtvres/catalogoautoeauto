import { useState } from "react";
import { Alert, Dropdown, Spinner } from "react-bootstrap";

// Botão "Exportar" dos relatórios. `gerar(formato)` chama a API e baixa o arquivo.
export default function BotaoExportar({ gerar, desativado }) {
  const [formato, setFormato] = useState(""); // "xlsx" | "pdf" enquanto baixa
  const [erro, setErro] = useState("");

  async function baixar(f) {
    setFormato(f);
    setErro("");
    try {
      await gerar(f);
    } catch (e) {
      setErro(e.message);
    } finally {
      setFormato("");
    }
  }

  return (
    <>
      <Dropdown align="end">
        <Dropdown.Toggle variant="outline-secondary" className="w-100" disabled={desativado || !!formato}>
          {formato ? <><Spinner size="sm" className="me-2" />Gerando...</> : "Exportar"}
        </Dropdown.Toggle>
        <Dropdown.Menu>
          <Dropdown.Item onClick={() => baixar("xlsx")}>Excel (.xlsx)</Dropdown.Item>
          <Dropdown.Item onClick={() => baixar("pdf")}>PDF</Dropdown.Item>
        </Dropdown.Menu>
      </Dropdown>
      {erro && <Alert variant="danger" className="py-1 px-2 mt-2 mb-0 small" dismissible onClose={() => setErro("")}>{erro}</Alert>}
    </>
  );
}
