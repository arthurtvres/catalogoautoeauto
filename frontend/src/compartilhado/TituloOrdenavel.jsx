import Dica from "./Dica";

// Título de coluna que ordena ao clicar (de novo inverte). `dica` explica como o número é calculado.
export default function TituloOrdenavel({ coluna, ordem, crescente, onOrdenar, children, dica, esquerda = false }) {
  const ativa = ordem === coluna;
  const rodape = ativa ? "Clique para inverter a ordem" : "Clique para ordenar por esta coluna";
  return (
    <th className={`${esquerda ? "" : "num "}rel-ordenavel${ativa ? " rel-ordem-ativa" : ""}`}
      aria-sort={ativa ? (crescente ? "ascending" : "descending") : "none"}>
      <button type="button" onClick={() => onOrdenar(coluna)} title={dica ? undefined : rodape}>
        {dica ? <Dica texto={dica} rodape={rodape}>{children}</Dica> : children}
        <span className="rel-seta" aria-hidden="true">{ativa ? (crescente ? "▲" : "▼") : "↕"}</span>
      </button>
    </th>
  );
}
