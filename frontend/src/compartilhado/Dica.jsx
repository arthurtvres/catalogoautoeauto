import { useId } from "react";
import { OverlayTrigger, Tooltip } from "react-bootstrap";

// Texto que explica um número: aparece ao passar o mouse (ou ao focar/tocar) em cima do rótulo.
// `texto` é a explicação; `rodape` é uma linha extra mais discreta (ex.: "Clique para ordenar").
export default function Dica({ texto, rodape, children }) {
  const id = useId();
  return (
    <OverlayTrigger placement="top" delay={{ show: 200, hide: 0 }}
      overlay={<Tooltip id={id} className="dica-calculo"><div>{texto}</div>{rodape && <div className="dica-rodape">{rodape}</div>}</Tooltip>}>
      <span className="rel-dica" tabIndex={0}>{children}</span>
    </OverlayTrigger>
  );
}
