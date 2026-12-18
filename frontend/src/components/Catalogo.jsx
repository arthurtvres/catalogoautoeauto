import { useEffect, useRef, useState } from "react";
import { Alert, Button, Container, Form, Navbar, Pagination, Spinner } from "react-bootstrap";
import { api } from "../lib/api";
import { supabase } from "../lib/supabase";
import { quando } from "../lib/formatar";
import ProdutoCard from "./ProdutoCard";
import ProdutoModal from "./ProdutoModal";

const POR_PAGINA = 24;

export default function Catalogo({ email }) {
  const [texto, setTexto] = useState("");
  const [busca, setBusca] = useState(""); // texto já "assentado" (debounce)
  const [categoriaId, setCategoriaId] = useState("");
  const [marcaId, setMarcaId] = useState("");
  const [emEstoque, setEmEstoque] = useState(false);
  const [pagina, setPagina] = useState(1);

  const [categorias, setCategorias] = useState([]);
  const [marcas, setMarcas] = useState([]);
  const [atualizacao, setAtualizacao] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");
  const [tentativa, setTentativa] = useState(0);
  const [aberto, setAberto] = useState(null);
  const topoRef = useRef(null);

  // Listas dos filtros + data da última atualização (refaz no "Tentar de novo").
  useEffect(() => {
    api.categorias().then(setCategorias).catch(() => {});
    api.marcas().then(setMarcas).catch(() => {});
    api.atualizacao().then(setAtualizacao).catch(() => {});
  }, [tentativa]);

  // Espera 350 ms parado de digitar antes de buscar.
  useEffect(() => {
    const t = setTimeout(() => {
      setBusca(texto.trim());
      setPagina(1);
    }, 350);
    return () => clearTimeout(t);
  }, [texto]);

  useEffect(() => {
    const controle = new AbortController();
    setCarregando(true);
    setErro("");
    api
      .produtos(
        {
          busca,
          categoria_id: categoriaId,
          marca_id: marcaId,
          em_estoque: emEstoque,
          pagina,
          por_pagina: POR_PAGINA,
        },
        controle.signal,
      )
      .then((r) => {
        setResultado(r);
        setCarregando(false);
      })
      .catch((e) => {
        if (e.name === "AbortError") return;
        setResultado(null); // não deixa lista velha na tela junto do erro
        setErro(e.message || "Algo deu errado. Tente de novo.");
        setCarregando(false);
      });
    return () => controle.abort();
  }, [busca, categoriaId, marcaId, emEstoque, pagina, tentativa]);

  const totalPaginas = resultado ? Math.max(1, Math.ceil(resultado.total / POR_PAGINA)) : 1;

  function irPara(n) {
    setPagina(n);
    topoRef.current?.scrollIntoView({ behavior: "smooth" });
  }

  function limpar() {
    setTexto("");
    setBusca(""); // sem esperar o "debounce": volta na hora
    setCategoriaId("");
    setMarcaId("");
    setEmEstoque(false);
    setPagina(1);
  }

  // Clique na logo = voltar para a home (tudo limpo, primeira página, topo da tela).
  function irParaInicio(e) {
    e.preventDefault();
    limpar();
    setAberto(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  const qtdFiltros = [texto.trim(), categoriaId, marcaId, emEstoque].filter(Boolean).length;
  const filtrando = qtdFiltros > 0;

  return (
    <>
      <div className="header-sticky">
        <Navbar data-bs-theme="dark" className="navbar-marca border-bottom border-3">
          <Container fluid style={{ maxWidth: 1280 }} className="flex-wrap gap-3">
            <Navbar.Brand
              href="/"
              onClick={irParaInicio}
              title="Voltar para o início"
              className="d-flex align-items-center gap-3 m-0"
            >
              <img src="/images/bandeirabrasil.png" alt="Brasil" className="bandeira-mark" />
              <img src="/images/logo.png" alt="Auto & Auto" className="logo-mark" />
              <span className="brand-nome d-none d-md-block">Catálogo Interno</span>
            </Navbar.Brand>

            <Form className="header-search" onSubmit={(e) => e.preventDefault()}>
              <Form.Control
                type="search"
                placeholder="Buscar por nome, código, marca, aplicação..."
                value={texto}
                onChange={(e) => setTexto(e.target.value)}
                aria-label="Buscar produto"
              />
            </Form>

            <div className="d-flex align-items-center gap-2 text-white small">
              <span className="d-none d-lg-inline opacity-75">{email}</span>
              <Button size="sm" variant="outline-light" onClick={() => supabase.auth.signOut()}>
                Sair
              </Button>
            </div>
          </Container>
        </Navbar>
      </div>

      <Container as="main" style={{ maxWidth: 1280 }} className="py-4 pb-5">
        <div ref={topoRef} />
        <div className="row g-2 align-items-center mb-3">
          <div className="col-12 col-md-4">
            <Form.Select value={categoriaId} onChange={(e) => { setCategoriaId(e.target.value); setPagina(1); }} aria-label="Categoria">
              <option value="">Todas as categorias</option>
              {categorias.map((c) => (
                <option key={c.id} value={c.id}>{c.nome} ({c.qtd_produtos})</option>
              ))}
            </Form.Select>
          </div>
          <div className="col-12 col-md-4">
            <Form.Select value={marcaId} onChange={(e) => { setMarcaId(e.target.value); setPagina(1); }} aria-label="Marca">
              <option value="">Todas as marcas</option>
              {marcas.map((m) => (
                <option key={m.id} value={m.id}>{m.nome} ({m.qtd_produtos})</option>
              ))}
            </Form.Select>
          </div>
          <div className="col-12 col-md-4 d-flex align-items-center gap-3">
            <Form.Check
              type="switch"
              id="so-estoque"
              label="Só com estoque"
              checked={emEstoque}
              onChange={(e) => { setEmEstoque(e.target.checked); setPagina(1); }}
            />
            {filtrando && (
              <button type="button" className="btn-limpar" onClick={limpar}>
                <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                  <path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" strokeWidth="2" strokeLinecap="round" fill="none" />
                </svg>
                Limpar filtros
                <span className="btn-limpar-qtd">{qtdFiltros}</span>
              </button>
            )}
          </div>
        </div>

        <div className="d-flex justify-content-between flex-wrap gap-2 text-secondary small mb-3">
          <span>
            {resultado
              ? `${resultado.total.toLocaleString("pt-BR")} produtos`
              : carregando
                ? "Carregando..."
                : ""}
            {carregando && resultado && <Spinner size="sm" className="ms-2" />}
          </span>
          {atualizacao?.atualizado_em && (
            <span>Preço e estoque atualizados em {quando(atualizacao.atualizado_em)}</span>
          )}
        </div>

        {erro && (
          <Alert variant="danger" className="d-flex justify-content-between align-items-center gap-3">
            <span>{erro}</span>
            <Button size="sm" variant="outline-danger" onClick={() => setTentativa((n) => n + 1)}>
              Tentar de novo
            </Button>
          </Alert>
        )}

        {resultado?.aproximada && (
          <Alert variant="warning" className="py-2">
            Não achei nada igual a “{busca}”. Mostrando os resultados mais parecidos.
          </Alert>
        )}

        {resultado && resultado.itens.length === 0 && !carregando && (
          <Alert variant="light" className="border text-center py-4">
            Nenhum produto encontrado. Tente outras palavras ou limpe os filtros.
          </Alert>
        )}

        <div className="row g-3" style={{ opacity: carregando ? 0.6 : 1, transition: "opacity .15s" }}>
          {resultado?.itens.map((p) => (
            <div key={p.id} className="col-12 col-sm-6 col-lg-4 col-xl-3">
              <ProdutoCard produto={p} onClick={() => setAberto(p)} />
            </div>
          ))}
        </div>

        {totalPaginas > 1 && (
          <Pagination className="justify-content-center mt-4 flex-wrap">
            <Pagination.Prev disabled={pagina === 1} onClick={() => irPara(pagina - 1)} />
            <Pagination.Item active>{pagina} de {totalPaginas}</Pagination.Item>
            <Pagination.Next disabled={pagina === totalPaginas} onClick={() => irPara(pagina + 1)} />
          </Pagination>
        )}
      </Container>

      <ProdutoModal produto={aberto} onFechar={() => setAberto(null)} />
    </>
  );
}
