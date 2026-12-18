import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./api";

const EM_ANDAMENTO = ["pendente", "rodando"];

// Botão "Atualizar agora": pede a atualização, acompanha até terminar e avisa o catálogo
// (aoTerminar) para recarregar a lista. Quem sincroniza de verdade é o computador da empresa.
export function useSincronizacao(aoTerminar) {
  const [estado, setEstado] = useState(null);
  const [erro, setErro] = useState("");
  const [pedindo, setPedindo] = useState(false);
  const eraAtivo = useRef(false);
  const aoTerminarRef = useRef(aoTerminar);
  aoTerminarRef.current = aoTerminar;

  const ler = useCallback(() => api.sincronizacao().then(setEstado).catch(() => {}), []);
  useEffect(() => { ler(); }, [ler]);

  const ativo = EM_ANDAMENTO.includes(estado?.status);

  // enquanto está atualizando, olha a cada 4 s
  useEffect(() => {
    if (!ativo) return undefined;
    const t = setInterval(ler, 4000);
    return () => clearInterval(t);
  }, [ativo, ler]);

  // terminou com sucesso depois de ter sido visto em andamento: recarrega o catálogo
  useEffect(() => {
    if (eraAtivo.current && estado?.status === "ok") aoTerminarRef.current?.();
    eraAtivo.current = ativo;
  }, [estado, ativo]);

  // botão travado por alguns minutos após uma atualização: relê quando liberar
  const espera = estado?.espera_segundos ?? 0;
  useEffect(() => {
    if (espera <= 0) return undefined;
    const t = setTimeout(ler, espera * 1000 + 500);
    return () => clearTimeout(t);
  }, [espera, ler]);

  const pedir = useCallback(async () => {
    setErro("");
    setPedindo(true);
    try {
      setEstado(await api.pedirSincronizacao());
    } catch (e) {
      setErro(e.message || "Não consegui pedir a atualização.");
      ler();
    } finally {
      setPedindo(false);
    }
  }, [ler]);

  return { estado, erro, pedindo, ativo, pedir };
}
