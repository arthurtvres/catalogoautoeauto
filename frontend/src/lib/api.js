import { supabase } from "./supabase";

const API = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

// Empresa que a pessoa está vendo (Auto e Auto, AutoLeve...). Vai em toda chamada.
let empresaAtual = null;
export const definirEmpresa = (e) => { empresaAtual = e; };

export class ErroApi extends Error {
  constructor(status, mensagem) {
    super(mensagem);
    this.status = status;
  }
}

// Chamada à API já com o token do login. Token vencido/inválido => sai da sessão.
// corpo: objeto (vai como JSON) ou FormData (envio de foto).
function montarUrl(caminho, params) {
  const url = new URL(`${API}${caminho}`, window.location.origin);
  for (const [chave, valor] of Object.entries(params)) {
    if (valor !== undefined && valor !== null && valor !== "" && valor !== false) {
      url.searchParams.set(chave, valor);
    }
  }
  return url;
}

async function cabecalhosDoLogin() {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  const cabecalhos = token ? { Authorization: `Bearer ${token}` } : {};
  if (empresaAtual) cabecalhos["X-Empresa"] = empresaAtual;
  return cabecalhos;
}

async function chamar(metodo, caminho, { params = {}, corpo, sinal } = {}) {
  const url = montarUrl(caminho, params);
  const cabecalhos = await cabecalhosDoLogin();
  let body;
  if (corpo instanceof FormData) {
    body = corpo; // o navegador define o Content-Type com o limite do multipart
  } else if (corpo !== undefined) {
    cabecalhos["Content-Type"] = "application/json";
    body = JSON.stringify(corpo);
  }

  let resposta;
  try {
    resposta = await fetch(url, { method: metodo, headers: cabecalhos, body, signal: sinal });
  } catch (e) {
    if (e.name === "AbortError") throw e; // busca antiga cancelada de propósito
    throw new ErroApi(0, "Sem conexão com o servidor. Confira a internet e tente de novo.");
  }

  if (resposta.status === 401) {
    await supabase.auth.signOut();
    throw new ErroApi(401, "Sessão expirada. Entre de novo.");
  }
  if (!resposta.ok) {
    let detalhe = "";
    try {
      detalhe = (await resposta.json()).detail ?? "";
    } catch {
      /* resposta sem JSON */
    }
    const msg =
      resposta.status >= 500 && !detalhe
        ? "O servidor teve um problema. Tente de novo em instantes."
        : typeof detalhe === "string" && detalhe
          ? detalhe
          : "Não consegui concluir. Tente de novo.";
    throw new ErroApi(resposta.status, msg);
  }
  if (resposta.status === 204) return null;
  try {
    return await resposta.json();
  } catch (e) {
    if (e.name === "AbortError") throw e; // busca antiga cancelada no meio da leitura: não é erro
    throw new ErroApi(resposta.status, "Resposta inesperada do servidor.");
  }
}

// Baixa um arquivo (Excel/PDF) gerado pelo servidor, com as permissões da pessoa.
async function baixar(caminho, params = {}) {
  let resposta;
  try {
    resposta = await fetch(montarUrl(caminho, params), { headers: await cabecalhosDoLogin() });
  } catch {
    throw new ErroApi(0, "Sem conexão com o servidor. Confira a internet e tente de novo.");
  }
  if (resposta.status === 401) {
    await supabase.auth.signOut();
    throw new ErroApi(401, "Sessão expirada. Entre de novo.");
  }
  if (!resposta.ok) {
    let detalhe = "";
    try { detalhe = (await resposta.json()).detail ?? ""; } catch { /* sem JSON */ }
    throw new ErroApi(resposta.status, typeof detalhe === "string" && detalhe ? detalhe : "Não consegui gerar o arquivo. Tente de novo.");
  }
  const nome = /filename="([^"]+)"/.exec(resposta.headers.get("Content-Disposition") ?? "")?.[1] ?? "relatorio";
  const endereco = URL.createObjectURL(await resposta.blob());
  const link = document.createElement("a");
  link.href = endereco;
  link.download = nome;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(endereco), 10000);
}

export const api = {
  eu: () => chamar("GET", "/eu"),
  produtos: (filtros, sinal) => chamar("GET", "/produtos", { params: filtros, sinal }),
  categorias: () => chamar("GET", "/categorias"),
  veiculos: (categoriaId) => chamar("GET", "/veiculos", { params: { categoria_id: categoriaId } }),
  atualizacao: () => chamar("GET", "/atualizacao"),
  sincronizacao: () => chamar("GET", "/sincronizacao"),
  pedirSincronizacao: () => chamar("POST", "/sincronizacao"),

  // comprador / admin
  editarProduto: (id, dados) => chamar("PATCH", `/produtos/${id}`, { corpo: dados }),
  enviarFoto: (id, arquivo) => {
    const form = new FormData();
    form.append("arquivo", arquivo, "foto.jpg");
    return chamar("POST", `/produtos/${id}/foto`, { corpo: form });
  },
  removerFoto: (id) => chamar("DELETE", `/produtos/${id}/foto`),
  relatorioMeses: () => chamar("GET", "/relatorios/meses"),
  relatorioRanking: (params, sinal) => chamar("GET", "/relatorios/ranking", { params, sinal }),
  vendedoresMeses: () => chamar("GET", "/relatorios/vendedores/meses"),
  vendedoresRanking: (params, sinal) => chamar("GET", "/relatorios/vendedores/ranking", { params, sinal }),
  alertas: (limite, sinal) => chamar("GET", "/alertas", { params: { limite }, sinal }),
  alertasTotal: () => chamar("GET", "/alertas/total"),
  produto: (id) => chamar("GET", `/produtos/${id}`),
  painel: (sinal) => chamar("GET", "/painel", { sinal }),
  estoqueParado: (params, sinal) => chamar("GET", "/relatorios/estoque-parado", { params, sinal }),
  exportarEstoqueParado: (params) => baixar("/relatorios/estoque-parado/exportar", params),
  clientesParados: (params, sinal) => chamar("GET", "/relatorios/clientes", { params, sinal }),
  exportarClientes: (params) => baixar("/relatorios/clientes/exportar", params),
  ruptura: (params, sinal) => chamar("GET", "/relatorios/ruptura", { params, sinal }),
  exportarRuptura: (params) => baixar("/relatorios/ruptura/exportar", params),
  exportarRanking: (params) => baixar("/relatorios/ranking/exportar", params),
  exportarVendedores: (params) => baixar("/relatorios/vendedores/ranking/exportar", params),
  catalogoPermissoes: () => chamar("GET", "/permissoes"),
  definirPermissoes: (id, permissoes) => chamar("PUT", `/usuarios/${id}/permissoes`, { corpo: { permissoes } }),
  usuarios: () => chamar("GET", "/usuarios"),
  criarUsuario: (dados) => chamar("POST", "/usuarios", { corpo: dados }),
  atualizarUsuario: (id, dados) => chamar("PATCH", `/usuarios/${id}`, { corpo: dados }),
  trocarSenha: (id, senha) => chamar("PUT", `/usuarios/${id}/senha`, { corpo: { senha } }),
};
