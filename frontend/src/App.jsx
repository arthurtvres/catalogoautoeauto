import { useEffect, useState } from "react";
import { Spinner } from "react-bootstrap";
import { api, definirEmpresa } from "./lib/api";
import { supabase } from "./lib/supabase";
import AcessoNegado from "./components/AcessoNegado";
import Login from "./components/Login";
import Catalogo from "./components/Catalogo";

const Carregando = () => (
  <div className="d-flex justify-content-center py-5">
    <Spinner />
  </div>
);

// Login feito: descobre quem é (vendedor, comprador, admin) antes de mostrar o catálogo.
function Autenticado({ userId }) {
  const [estado, setEstado] = useState({ carregando: true });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    let vivo = true;
    setEstado({ carregando: true });
    api
      .eu()
      .then((eu) => {
        if (!vivo) return;
        // empresa que essa máquina estava vendo (se ainda tem acesso a ela)
        let salva = null;
        try { salva = localStorage.getItem("empresa"); } catch { /* sem storage: usa a primeira */ }
        const empresa = eu.empresas.includes(salva) ? salva : eu.empresas[0];
        definirEmpresa(empresa);
        setEstado({ eu, empresa });
      })
      .catch((erro) => vivo && setEstado({ erro }));
    return () => {
      vivo = false;
    };
  }, [userId, tentativa]);

  if (estado.carregando) return <Carregando />;
  if (estado.erro?.status === 403) return <AcessoNegado mensagem={estado.erro.message} />;
  if (estado.erro) {
    return <AcessoNegado mensagem={estado.erro.message} onTentar={() => setTentativa((n) => n + 1)} />;
  }
  function trocarEmpresa(empresa) {
    definirEmpresa(empresa); // antes de a tela nova buscar os dados
    try { localStorage.setItem("empresa", empresa); } catch { /* sem storage: vale só até recarregar */ }
    setEstado((s) => ({ ...s, empresa }));
  }

  // key = empresa: ao trocar, a tela recomeça do zero (filtros, página, busca)
  return <Catalogo key={estado.empresa} eu={estado.eu} empresa={estado.empresa} onTrocarEmpresa={trocarEmpresa} />;
}

export default function App() {
  // undefined = ainda checando se já tem login guardado
  const [sessao, setSessao] = useState(undefined);

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => setSessao(data.session));
    const { data } = supabase.auth.onAuthStateChange((_evento, nova) => setSessao(nova));
    return () => data.subscription.unsubscribe();
  }, []);

  if (sessao === undefined) return <Carregando />;
  return sessao ? <Autenticado userId={sessao.user.id} /> : <Login />;
}
