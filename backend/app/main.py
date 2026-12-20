import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core import banco_sistema
from app.core.config import settings
from app.core.erros import Recusado
from app.modules.alertas.router import router as alertas_router
from app.modules.painel.router import router as painel_router
from app.modules.produtos.router import router as produtos_router
from app.modules.relatorios.router import router as relatorios_router
from app.modules.sincronizacao.router import router as sincronizacao_router
from app.modules.usuarios.router import router as usuarios_router


@asynccontextmanager
async def ciclo_de_vida(_app: FastAPI):
    yield
    banco_sistema.fechar()


logger = logging.getLogger("catalogo")

_producao = settings.ambiente == "producao"

app = FastAPI(
    title="Catálogo Auto & Auto",
    lifespan=ciclo_de_vida,
    # Em produção a documentação da API não fica pública
    docs_url=None if _producao else "/docs",
    redoc_url=None,
    openapi_url=None if _producao else "/openapi.json",
)


@app.exception_handler(Recusado)
async def tratar_recusado(_request: Request, erro: Recusado):
    return JSONResponse(status_code=erro.status, content={"detail": erro.mensagem})


@app.exception_handler(RequestValidationError)
async def tratar_dados_invalidos(_request: Request, _erro: RequestValidationError):
    # A tela mostra "detail" como texto; a lista técnica do FastAPI não serve para isso.
    return JSONResponse(status_code=422, content={"detail": "Confira os dados enviados."})


# Fica DENTRO do CORS (que é adicionado depois): assim até o erro 500 sai com os
# cabeçalhos de CORS e o navegador mostra a mensagem em vez de "Failed to fetch".
@app.middleware("http")
async def capturar_erros(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Erro não tratado em %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Erro interno. Tente de novo."})


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origens,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Empresa"],
)


@app.get("/saude")
def saude():
    return {"ok": True}


app.include_router(usuarios_router)
app.include_router(produtos_router)
app.include_router(sincronizacao_router)
app.include_router(relatorios_router)
app.include_router(painel_router)
app.include_router(alertas_router)
