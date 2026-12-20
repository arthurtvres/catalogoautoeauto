import { useEffect, useState } from "react";
import { candidatasFoto } from "../../lib/formatar";

function Placeholder() {
  return (
    <div className="d-flex flex-column align-items-center gap-2 text-secondary" style={{ opacity: 0.45 }}>
      <svg viewBox="0 0 48 48" fill="none" width="48" height="48" aria-hidden="true">
        <rect x="6" y="10" width="36" height="28" rx="3" stroke="currentColor" strokeWidth="2" />
        <circle cx="17" cy="21" r="4" stroke="currentColor" strokeWidth="2" />
        <path d="M6 34l9-9 6 6 7-9 14 12" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
      </svg>
      <span className="small">Foto em breve</span>
    </div>
  );
}

// Foto do R2: tenta .JPG, .jpg e .png. Foto enviada pelo comprador (personalizada): só a própria URL.
// Se nenhuma existir, mostra o aviso "Foto em breve".
export default function Foto({ url, alt, personalizada = false }) {
  const [tentativa, setTentativa] = useState(0);
  const candidatas = personalizada && url ? [url] : candidatasFoto(url);
  useEffect(() => setTentativa(0), [url]);

  if (tentativa >= candidatas.length) return <Placeholder />;
  return (
    <img
      src={candidatas[tentativa]}
      alt={alt}
      className="produto-img"
      loading="lazy"
      onError={() => setTentativa((n) => n + 1)}
    />
  );
}
