const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const numero = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 3 });
const dataHora = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });

export const dinheiro = (v) => (v == null ? "—" : moeda.format(v));
// Valor de compra: 2 casas (R$ 39,93). Só abaixo de R$ 10 mostra até 4 (parafuso a R$ 0,6385),
// porque ali arredondar esconde o custo de verdade.
const moedaPreciso = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL", minimumFractionDigits: 2, maximumFractionDigits: 4 });
export const dinheiroPreciso = (v) => (v == null ? "—" : v >= 10 ? moeda.format(v) : moedaPreciso.format(v));

// "2026-05-21" -> "21/05/2026" (sem passar por Date, para o fuso não mudar o dia)
export const dataBR = (iso) => (iso ? iso.split("-").reverse().join("/") : "—");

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

export const EMPRESA = { autoeauto: "Auto e Auto", autoleve: "AutoLeve" };
export const PAPEL = { admin: "Admin", geral: "Acesso geral", comprador: "Comprador", vendedor: "Vendedor" };
export const ehGestor = (eu) => eu?.papel === "admin" || eu?.papel === "comprador";
// Tela Usuários: quem cadastra gente (o acesso geral cadastra comprador e vendedor)
export const gereUsuarios = (eu) => ehGestor(eu) || eu?.papel === "geral";
// Tem algum relatório liberado? (a lista de relatórios mostra só os que a pessoa pode abrir)
// Alertas: quem tem pelo menos um assunto liberado (ruptura, sem preço ou sem custo).
export const veAlertas = (eu) => ['relatorio_ruptura', 'editar_produtos', 'ver_custo'].some((p) => eu?.permissoes?.includes(p));
export const veRelatorios = (eu) => !!eu?.permissoes?.some((p) => p.startsWith("relatorio_"));

// Senha aleatória fácil de ditar (sem letras parecidas: 0/O, 1/l/I).
export function gerarSenha(tamanho = 10) {
  const letras = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const bytes = crypto.getRandomValues(new Uint32Array(tamanho));
  return Array.from(bytes, (b) => letras[b % letras.length]).join("");
}

const NOMES_MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"];
// "2026-12-01" -> "Dezembro/2026" (sem passar por Date, para o fuso não mudar o mês)
export const nomeMes = (iso) => {
  const [a, m] = iso.split("-");
  const nome = NOMES_MES[Number(m) - 1];
  return `${nome.charAt(0).toUpperCase()}${nome.slice(1)}/${a}`;
};

// Permissão liberada para a pessoa (padrão da função ou personalizada pelo admin; vem em /eu).
export const pode = (eu, chave) => !!eu?.permissoes?.includes(chave);
