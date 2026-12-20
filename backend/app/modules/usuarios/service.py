"""Regras de usuários: quem pode cadastrar/alterar quem."""
import re
import uuid

from app.core import empresas as cadastro_empresas, supabase_api
from app.core.erros import Recusado
from app.modules.usuarios import acesso, permissoes, repository

# Quem cria quem. Admin só existe por cadastro direto no banco.
CRIA = {"admin": {"geral", "comprador", "vendedor"}, "geral": {"comprador", "vendedor"}, "comprador": {"vendedor"}}
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SENHA_MIN, SENHA_MAX = 8, 72  # 72 = limite do bcrypt usado pelo Supabase


def _nome(nome: str) -> str:
    nome = " ".join((nome or "").split())
    if not 2 <= len(nome) <= 80:
        raise Recusado("Informe o nome (de 2 a 80 letras).")
    return nome


def _senha(senha: str) -> str:
    if not SENHA_MIN <= len(senha or "") <= SENHA_MAX or len((senha or "").encode()) > SENHA_MAX:
        raise Recusado(f"A senha precisa ter de {SENHA_MIN} a {SENHA_MAX} caracteres.")
    return senha


def _pode_gerir(autor: dict, alvo: dict) -> bool:
    if alvo["id"] == autor["id"]:
        return True
    if autor["papel"] == "admin":
        return alvo["papel"] != "admin"
    if autor["papel"] == "geral":
        return alvo["papel"] in ("comprador", "vendedor")
    return autor["papel"] == "comprador" and alvo["papel"] == "vendedor"


def _alvo(autor: dict, user_id: str) -> dict:
    try:
        uuid.UUID(user_id)
    except ValueError:
        raise Recusado("Usuário não encontrado.", 404)
    alvo = repository.buscar(user_id)
    if alvo is None:
        raise Recusado("Usuário não encontrado.", 404)
    if not _pode_gerir(autor, alvo):
        raise Recusado("Você não tem permissão para mexer nesse usuário.", 403)
    return alvo


def _empresas(autor: dict, lista) -> list[str] | None:
    """Quem pode ver quais empresas: só admin e acesso geral definem. None = não mexe / usa o padrão."""
    if lista is None:
        return None
    if autor["papel"] not in ("admin", "geral"):
        raise Recusado("Só o admin e o acesso geral liberam acesso às empresas.", 403)
    lista = [e for e in cadastro_empresas.TODAS if e in set(lista)]  # tira repetidas, mantém a ordem
    if not lista:
        raise Recusado("Escolha pelo menos uma empresa.")
    return lista


def _publico(u: dict) -> dict:
    """Linha do banco -> o que a tela recebe (permissões já resolvidas)."""
    return {**u, "permissoes": permissoes.efetivas(u["papel"], u.get("permissoes")),
            "personalizadas": u.get("permissoes") is not None and u["papel"] != "admin"}


def listar(autor: dict) -> list[dict]:
    papeis = {"admin": ["admin", "geral", "comprador", "vendedor"], "geral": ["comprador", "vendedor"]}.get(autor["papel"], ["vendedor"])
    return [_publico(u) for u in repository.listar(papeis)]


def definir_permissoes(autor: dict, user_id: str, lista) -> dict:
    """Só o admin. lista=None volta ao padrão da função. O admin não é personalizável."""
    if autor["papel"] != "admin":
        raise Recusado("Só o admin muda as permissões.", 403)
    alvo = _alvo(autor, user_id)
    if alvo["papel"] == "admin":
        raise Recusado("O admin sempre tem todas as permissões.", 403)
    if lista is not None:
        try:
            lista = permissoes.validar(lista)
        except ValueError as erro:
            raise Recusado(str(erro))
    novo = repository.definir_permissoes(alvo["id"], lista)
    acesso.esquecer(alvo["id"])
    return _publico(novo)


def criar(autor: dict, nome: str, email: str, senha: str, papel: str, empresas=None) -> dict:
    papel = (papel or "").strip().lower()
    if papel not in CRIA.get(autor["papel"], set()):
        raise Recusado("Você não pode cadastrar esse tipo de usuário.", 403)
    nome = _nome(nome)
    email = (email or "").strip().lower()
    if not _EMAIL.match(email) or len(email) > 120:
        raise Recusado("E-mail inválido.")
    senha = _senha(senha)
    empresas = _empresas(autor, empresas) or [cadastro_empresas.PADRAO]

    user_id = supabase_api.criar_usuario(email, senha, nome)
    try:
        return _publico(repository.inserir(user_id, nome, email, papel, autor["id"], empresas))
    except Exception:
        supabase_api.apagar_usuario(user_id)  # não deixa login sem perfil
        raise


def atualizar(autor: dict, user_id: str, nome=None, ativo=None, papel=None, empresas=None) -> dict:
    alvo = _alvo(autor, user_id)
    proprio = alvo["id"] == autor["id"]

    if nome is not None:
        nome = _nome(nome)
    if papel is not None:
        papel = papel.strip().lower()
        if autor["papel"] not in ("admin", "geral") or proprio or papel not in CRIA[autor["papel"]]:
            raise Recusado("Você não pode mudar o tipo desse usuário.", 403)
    empresas = _empresas(autor, empresas)
    if ativo is not None and proprio:
        raise Recusado("Você não pode desativar o próprio acesso.", 403)

    if ativo is not None and ativo != alvo["ativo"]:
        supabase_api.definir_banido(alvo["id"], banido=not ativo)
    novo = repository.atualizar(alvo["id"], nome=nome, ativo=ativo, papel=papel, empresas=empresas)
    if papel is not None and papel != alvo["papel"]:
        novo = repository.definir_permissoes(alvo["id"], None)  # mudou de função: volta ao padrão da nova
    acesso.esquecer(alvo["id"])
    return _publico(novo)


def trocar_senha(autor: dict, user_id: str, senha: str) -> None:
    alvo = _alvo(autor, user_id)
    supabase_api.trocar_senha(alvo["id"], _senha(senha))
