import { useEffect, useState } from "react";
import { Spinner } from "react-bootstrap";
import { supabase } from "./lib/supabase";
import Login from "./components/Login";
import Catalogo from "./components/Catalogo";

export default function App() {
  // undefined = ainda checando se já tem login guardado
  const [sessao, setSessao] = useState(undefined);

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => setSessao(data.session));
    const { data } = supabase.auth.onAuthStateChange((_evento, nova) => setSessao(nova));
    return () => data.subscription.unsubscribe();
  }, []);

  if (sessao === undefined) {
    return (
      <div className="d-flex justify-content-center py-5">
        <Spinner />
      </div>
    );
  }
  return sessao ? <Catalogo email={sessao.user.email} /> : <Login />;
}
