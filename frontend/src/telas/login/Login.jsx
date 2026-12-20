import { useState } from "react";
import { Form } from "react-bootstrap";
import { supabase } from "../../lib/supabase";

const CHAVE_EMAIL = "login_email";

// Só o e-mail fica guardado neste computador (nunca a senha).
function emailSalvo() {
  try { return localStorage.getItem(CHAVE_EMAIL) || ""; } catch { return ""; }
}

const Olho = ({ aberto }) => (
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" />
    <circle cx="12" cy="12" r="3" />
    {!aberto && <path d="M4 4l16 16" />}
  </svg>
);

export default function Login() {
  const [email, setEmail] = useState(emailSalvo);
  const [lembrar, setLembrar] = useState(() => emailSalvo() !== "");
  const [senha, setSenha] = useState("");
  const [mostrar, setMostrar] = useState(false);
  const [capsLigado, setCapsLigado] = useState(false);
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function entrar(e) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    const { error } = await supabase.auth.signInWithPassword({ email: email.trim(), password: senha });
    setEnviando(false);
    if (error) { setErro("E-mail ou senha incorretos."); setSenha(""); return; } // mantém o e-mail digitado
    try {
      if (lembrar) localStorage.setItem(CHAVE_EMAIL, email.trim());
      else localStorage.removeItem(CHAVE_EMAIL);
    } catch { /* navegador sem armazenamento: só não lembra */ }
  }

  return (
    <div className="login-tela">
      
      <main className="login-form-lado">
        <div className="login-cartao">
          <div className="login-logos">
            <img src="/images/logo.png" alt="Auto e Auto" />
            <span className="login-placa-div" aria-hidden="true" />
            <img src="/images/logo-autoleve.png" alt="AutoLeve" />
          </div>
          <h1>Entrar</h1>
          <p className="login-sub">Use o e-mail e a senha cadastrados para você.</p>
          <Form onSubmit={entrar} noValidate={false}>
            <Form.Group className="mb-3" controlId="login-email">
              <Form.Label>E-mail</Form.Label>
              <Form.Control type="email" name="email" autoComplete="username" placeholder="seu@email.com"
                value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus={!email} />
            </Form.Group>
            <Form.Group className="mb-3" controlId="login-senha">
              <Form.Label>Senha</Form.Label>
              <div className="login-senha">
                <Form.Control type={mostrar ? "text" : "password"} name="password" autoComplete="current-password" placeholder="Digite sua senha"
                  value={senha} onChange={(e) => setSenha(e.target.value)} required autoFocus={!!email}
                  onKeyUp={(e) => setCapsLigado(e.getModifierState?.("CapsLock") ?? false)} onBlur={() => setCapsLigado(false)} />
                <button type="button" className="login-olho" onClick={() => setMostrar(!mostrar)}
                  aria-label={mostrar ? "Esconder senha" : "Mostrar senha"} title={mostrar ? "Esconder senha" : "Mostrar senha"}>
                  <Olho aberto={mostrar} />
                </button>
              </div>
              {capsLigado && <div className="login-aviso" role="status">Caps Lock ligado</div>}
              {erro && <div className="login-erro" role="alert">{erro}</div>}
            </Form.Group>
            <Form.Check type="checkbox" id="lembrar-email" className="mb-4" label="Lembrar meu e-mail neste computador"
              checked={lembrar} onChange={(e) => setLembrar(e.target.checked)} />
            <button type="submit" className="login-botao" disabled={enviando}>{enviando ? "Entrando..." : "Entrar"}</button>
          </Form>
          <p className="login-ajuda">Esqueceu a senha? Fale com o responsável.</p>
        </div>
        <footer className="login-rodape">Uso interno · Grupo Auto © {new Date().getFullYear()}</footer>
      </main>
    </div>
  );
}
