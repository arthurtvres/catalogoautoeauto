// Título de coluna que ordena ao clicar (de novo inverte). Usado nas tabelas dos relatórios.
export default function TituloOrdenavel({ coluna, ordem, crescente, onOrdenar, children, esquerda = false }) {
  const ativa = ordem === coluna;
  return (
    <th className={`${esquerda ? "" : "num "}rel-ordenavel${ativa ? " rel-ordem-ativa" : ""}`}
      aria-sort={ativa ? (crescente ? "ascending" : "descending") : "none"}>
      <button type="button" onClick={() => onOrdenar(coluna)} title={ativa ? "Clique para inverter" : "Ordenar por esta coluna"}>
        {children}<span className="rel-seta" aria-hidden="true">{ativa ? (crescente ? "▲" : "▼") : "↕"}</span>
      </button>
    </th>
  );
}
