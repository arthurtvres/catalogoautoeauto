import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "bootstrap/dist/css/bootstrap.min.css";
import "./tema.css";
import App from "./App.jsx";
import ErroTela from "./compartilhado/ErroTela.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <ErroTela>
      <App />
    </ErroTela>
  </StrictMode>,
);
