const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const numero = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 3 });
const dataHora = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });

export const dinheiro = (v) => (v == null ? "—" : moeda.format(v));
export const quantidade = (v) => numero.format(v ?? 0);

// A API devolve a hora de Brasília sem fuso; mostramos do jeito que veio.
export const quando = (iso) => (iso ? dataHora.format(new Date(iso)) : "—");

// Foto: tenta .JPG, depois .jpg e .png (alguns arquivos antigos têm essas extensões).
export function candidatasFoto(url) {
  if (!url) return [];
  const base = url.replace(/\.[A-Za-z]+$/, "");
  return [`${base}.JPG`, `${base}.jpg`, `${base}.png`];
}

// O Age guarda categorias em MAIÚSCULAS; na tela mostramos "Anéis o-ring"-style: Primeira Letra Maiúscula.
const MINUSCULAS = new Set(["de", "da", "do", "das", "dos", "e", "em", "para", "com"]);
export const titulo = (texto) =>
  String(texto ?? "")
    .toLowerCase()
    .split(" ")
    .map((w, i) => (i > 0 && MINUSCULAS.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)))
    .join(" ");
