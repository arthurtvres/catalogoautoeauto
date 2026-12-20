import { useEffect, useState } from "react";
import { FAVICON_AUTOLEVE } from "../lib/faviconAutoleve";
import { api } from "../lib/api";
import { gereUsuarios, veAlertas, veRelatorios } from "../lib/formatar";
import { useSincronizacao } from "../lib/useSincronizacao";
import Alertas from "../telas/alertas/Alertas";
import Catalogo from "../telas/catalogo/Catalogo";
import Painel from "../telas/painel/Painel";
import RelatoriosHub from "../telas/relatorios/RelatoriosHub";
import Sidebar from "./Sidebar";
import Usuarios from "../telas/usuarios/Usuarios";

// Telas do sistema. Tela nova = entrada aqui + <Item> na Sidebar.
const PAGINAS = {
  catalogo: { Tela: Catalogo },
  painel: { Tela: Painel, podeVer: veRelatorios },
  alertas: { Tela: Alertas, podeVer: veAlertas },
  relatorios: { Tela: RelatoriosHub, podeVer: veRelatorios },
  usuarios: { Tela: Usuarios, podeVer: gereUsuarios },
};

const lerHash = () => (window.location.hash.replace(/^#\/?/, "") || "catalogo");

// true quando a tela é larga (computador): aí o menu fica fixo à esquerda
function useTelaLarga() {
  const consulta = "(min-width: 992px)";
  const [larga, setLarga] = useState(() => window.matchMedia(consulta).matches);
  useEffect(() => {
    const m = window.matchMedia(consulta);
    const mudou = () => setLarga(m.matches);
    m.addEventListener("change", mudou);
    return () => m.removeEventListener("change", mudou);
  }, []);
  return larga;
}

// Moldura do sistema: menu à esquerda + a tela escolhida. Cuida do que vale para todas as telas
// (menu, usuários, botão "Atualizar agora", ícone da aba).
export default function Shell({ eu, empresa, onTrocarEmpresa }) {
  const [hash, setHash] = useState(lerHash);
  const [menuAberto, setMenuAberto] = useState(false);
  const [versao, setVersao] = useState(0); // sobe quando uma atualização termina: as telas recarregam
  const [inicio, setInicio] = useState(0); // sobe ao clicar na logo: o catálogo recomeça limpo
  const [alertas, setAlertas] = useState(0); // número vermelho do menu
  const larga = useTelaLarga();
  const sync = useSincronizacao(() => setVersao((v) => v + 1));

  useEffect(() => {
    const mudou = () => setHash(lerHash());
    window.addEventListener("hashchange", mudou);
    return () => window.removeEventListener("hashchange", mudou);
  }, []);

  // Total de alertas no menu: recarrega ao trocar de empresa, depois de atualizar e ao mudar de tela
  useEffect(() => {
    if (!veAlertas(eu)) return;
    api.alertasTotal().then((r) => setAlertas(r.total)).catch(() => {});
  }, [eu, empresa, versao, hash]);

  // Ícone da aba do navegador: "AL" na AutoLeve, o de sempre na Auto e Auto
  useEffect(() => {
    const icone = empresa === "autoleve" ? FAVICON_AUTOLEVE : "/images/logo.png";
    document.querySelectorAll('link[rel="icon"], link[rel="apple-touch-icon"]').forEach((l) => { l.href = icone; });
  }, [empresa]);

  // tela desconhecida ou sem permissão: volta para o catálogo
  // o endereço pode ter subtela: #/relatorios/produtos -> tela "relatorios", subtela "produtos"
  const [base, subtela] = hash.split("/");
  const pagina = PAGINAS[base] && (!PAGINAS[base].podeVer || PAGINAS[base].podeVer(eu)) ? base : "catalogo";
  const { Tela } = PAGINAS[pagina];

  const ir = (p) => { window.location.hash = `#/${p}`; window.scrollTo({ top: 0 }); };
  const irInicio = () => { setInicio((n) => n + 1); ir("catalogo"); };

  return (
    <div className={`shell${larga ? " shell-fixa" : ""}`}>
      <Sidebar fixa={larga} aberto={menuAberto} onFechar={() => setMenuAberto(false)} sync={sync} empresa={empresa}
        onTrocarEmpresa={onTrocarEmpresa} eu={eu} pagina={pagina} alertas={alertas} onIr={ir} onInicio={irInicio}
        />
      <div className="shell-conteudo">
        <Tela key={`${empresa}-${inicio}`} eu={eu} empresa={empresa} sync={sync} versao={versao}
          fixa={larga} onMenu={() => setMenuAberto(true)} subtela={subtela} onIr={ir} />
      </div>
    </div>
  );
}
