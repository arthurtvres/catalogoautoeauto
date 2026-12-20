import { useEffect, useState } from "react";

// Busca de um relatório: refaz quando `deps` muda, cancela a busca antiga e guarda resultado/erro.
// `buscar(sinal)` devolve a Promise da API.
export default function useConsulta(buscar, deps) {
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    const controle = new AbortController();
    setCarregando(true);
    setErro("");
    buscar(controle.signal)
      .then((r) => { setResultado(r); setErro(""); setCarregando(false); })
      .catch((e) => {
        if (e.name === "AbortError") return;
        setResultado(null);
        setErro(e.message || "Algo deu errado. Tente de novo.");
        setCarregando(false);
      });
    return () => controle.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tentativa]);

  return { resultado, carregando, erro, tentar: () => setTentativa((n) => n + 1) };
}
