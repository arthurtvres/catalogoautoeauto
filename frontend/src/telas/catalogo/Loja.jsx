import { dinheiro, quantidade } from "../../lib/formatar";

// Preço e estoque de uma loja (Imperatriz ou Marabá).
export default function Loja({ nome, dados, unidade }) {
  const tem = dados.disponivel > 0;
  return (
    <div className="loja-bloco h-100">
      <div className="loja-nome">{nome}</div>
      <div className="loja-preco">{dinheiro(dados.preco)}</div>
      <div className={tem ? "estoque-ok" : "estoque-zero"} style={{ fontSize: 14 }}>
        {tem ? `${quantidade(dados.disponivel)} ${unidade ?? ""} disp.` : "Sem estoque"}
      </div>
    </div>
  );
}
