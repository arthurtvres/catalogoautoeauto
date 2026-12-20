"""Rotas de usuários e de "quem sou eu"."""
from fastapi import APIRouter, Depends

from app.modules.usuarios import service
from app.modules.usuarios.acesso import gere_usuarios, perfil_logado, so_admin
from app.modules.usuarios.schemas import Eu, NovaSenha, PermissoesNovas, Usuario, UsuarioAtualiza, UsuarioNovo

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


@router.put("/usuarios/{user_id}/permissoes", response_model=Usuario)
def permissoes(user_id: str, dados: PermissoesNovas, perfil: dict = Depends(so_admin)):
    """Só o admin. permissoes=null volta ao padrão da função."""
    return service.definir_permissoes(perfil, user_id, dados.permissoes)


@router.get("/permissoes", response_model=list[dict])
def catalogo_permissoes(perfil: dict = Depends(so_admin)):
    """Lista do que dá para liberar (texto e grupo) e o padrão de cada função: a tela monta o modal com isto."""
    from app.modules.usuarios import permissoes as p
    padrao = {f: [c for c in p.CHAVES if c in conj] for f, conj in p.PADRAO.items()}
    return [{"chave": c, "texto": t, "grupo": g, "padrao_de": [f for f, l in padrao.items() if c in l]} for c, t, g in p.CATALOGO]
