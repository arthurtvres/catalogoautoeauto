"""Rotas de usuários e de "quem sou eu"."""
from fastapi import APIRouter, Depends

from app.modules.usuarios import service
from app.modules.usuarios.acesso import gere_usuarios, perfil_logado
from app.modules.usuarios.schemas import Eu, NovaSenha, Usuario, UsuarioAtualiza, UsuarioNovo

router = APIRouter()


@router.get("/eu", response_model=Eu)
def eu(perfil: dict = Depends(perfil_logado)):
    """A tela usa isto para saber o que mostrar (botões de editar, tela de usuários)."""
    return perfil


@router.get("/usuarios", response_model=list[Usuario])
def listar(perfil: dict = Depends(gere_usuarios)):
    return service.listar(perfil)


@router.post("/usuarios", response_model=Usuario, status_code=201)
def criar(dados: UsuarioNovo, perfil: dict = Depends(gere_usuarios)):
    return service.criar(perfil, dados.nome, dados.email, dados.senha, dados.papel, dados.empresas)


@router.patch("/usuarios/{user_id}", response_model=Usuario)
def atualizar(user_id: str, dados: UsuarioAtualiza, perfil: dict = Depends(gere_usuarios)):
    return service.atualizar(perfil, user_id, dados.nome, dados.ativo, dados.papel, dados.empresas)


@router.put("/usuarios/{user_id}/senha", status_code=204)
def trocar_senha(user_id: str, dados: NovaSenha, perfil: dict = Depends(gere_usuarios)):
    service.trocar_senha(perfil, user_id, dados.senha)
