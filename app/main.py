import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core import banco_sistema
from app.core.config import settings
from app.modules.produtos.router import router as produtos_router


@asynccontextmanager
async def ciclo_de_vida(_app: FastAPI):
    yield
    banco_sistema.fechar()


logger = logging.getLogger("catalogo")

app = FastAPI(title="Catálogo Auto & Auto", lifespan=ciclo_de_vida)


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
    allow_methods=["GET"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/saude")
def saude():
    return {"ok": True}


app.include_router(produtos_router)
