// Ícone de atualizar (duas setas em círculo). Gira enquanto atualiza.
export function IconeAtualizar({ girando = false, tamanho = 22 }) {
  return (
    <svg viewBox="0 0 24 24" width={tamanho} height={tamanho} fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className={girando ? "icone-girando" : undefined}>
      <path d="M20 11a8 8 0 0 0-14.3-4.5L4 8.5" />
      <path d="M4 4v4.5h4.5" />
      <path d="M4 13a8 8 0 0 0 14.3 4.5l1.7-2" />
      <path d="M20 20v-4.5h-4.5" />
    </svg>
  );
}

// Texto curto do estado (serve de dica do botão e de legenda no menu).
export function textoAtualizar({ estado, erro, ativo }) {
  const espera = estado?.espera_segundos ?? 0;
  if (ativo) return "Atualizando… costuma levar cerca de 1 minuto.";
  if (erro) return erro;
  if (estado?.status === "erro") return estado.mensagem;
  if (espera > 0) return `Acabou de atualizar. Disponível de novo em ${Math.ceil(espera / 60)} min.`;
  return "Atualizar preço, estoque e última compra agora";
}

// Botão do topo, ao lado do menu.
export default function BotaoAtualizar({ sync }) {
  const { estado, pedindo, ativo, pedir } = sync;
  const travado = ativo || pedindo || (estado?.espera_segundos ?? 0) > 0;
  const texto = textoAtualizar(sync);
  return (
    <button type="button" className="btn-menu" onClick={pedir} disabled={travado} title={texto} aria-label="Atualizar agora">
      <IconeAtualizar girando={ativo || pedindo} />
    </button>
  );
}
