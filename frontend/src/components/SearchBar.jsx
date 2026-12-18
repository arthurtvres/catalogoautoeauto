import { Form } from "react-bootstrap";

export default function SearchBar({ value, onChange }) {
  return (
    <div className="position-relative d-flex align-items-center">
      <svg
        className="position-absolute"
        style={{ left: 12, width: 17, height: 17, color: "rgba(255,255,255,0.55)", pointerEvents: "none" }}
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
      >
        <circle cx="11" cy="11" r="8" />
        <line x1="21" y1="21" x2="16.65" y2="16.65" />
      </svg>
      <Form.Control
        type="text"
        placeholder="Buscar por nome, código, marca ou aplicação..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
        aria-label="Buscar produto"
        style={{ paddingLeft: 40, paddingRight: value ? 34 : undefined }}
      />
      {value && (
        <button type="button" className="search-clear" onClick={() => onChange("")} aria-label="Limpar busca">
          ✕
        </button>
      )}
    </div>
  );
}
