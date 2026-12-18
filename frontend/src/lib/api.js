import { supabase } from "./supabase";

const API = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

export class ErroApi extends Error {
  constructor(status, mensagem) {
    super(mensagem);
    this.status = status;
  }
}

// GET na API já com o token do login. Token vencido/inválido => sai da sessão.
async function pegar(caminho, parametros = {}, sinal) {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;

  const url = new URL(`${API}${caminho}`, window.location.origin);
  for (const [chave, valor] of Object.entries(parametros)) {
    if (valor !== undefined && valor !== null && valor !== "" && valor !== false) {
      url.searchParams.set(chave, valor);
    }
  }

  let resposta;
  try {
    resposta = await fetch(url, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      signal: sinal,
    });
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
      resposta.status >= 500
        ? "O servidor teve um problema. Tente de novo em instantes."
        : typeof detalhe === "string" && detalhe
          ? detalhe
          : "Não consegui carregar os produtos.";
    throw new ErroApi(resposta.status, msg);
  }
  try {
    return await resposta.json();
  } catch {
    throw new ErroApi(resposta.status, "Resposta inesperada do servidor.");
  }
}

export const api = {
  produtos: (filtros, sinal) => pegar("/produtos", filtros, sinal),
  categorias: () => pegar("/categorias"),
  veiculos: (categoriaId) => pegar("/veiculos", { categoria_id: categoriaId }),
  atualizacao: () => pegar("/atualizacao"),
};
