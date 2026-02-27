# app/dependencies.py

import logging
from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse
from app.auth import decode_access_token
from app.repositories.users import user_repository

logger = logging.getLogger(__name__)


def _is_api_request(request: Request) -> bool:
    """Retorna True se for uma requisição de API (espera JSON), False se for navegação de browser"""
    return request.url.path.startswith("/api/") or "application/json" in request.headers.get("accept", "")


async def get_current_user(request: Request) -> dict:
    """
    Extrai e valida o usuário atual a partir do token JWT no cookie.
    Para rotas de browser: redireciona para login.
    Para rotas de API: lança HTTPException 401.
    """
    token = request.cookies.get("access_token")

    if not token:
        if _is_api_request(request):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autenticado")
        return RedirectResponse(url="/auth/login", status_code=303)  # type: ignore[return-value]

    payload = decode_access_token(token)

    if not payload:
        if _is_api_request(request):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
        return RedirectResponse(url="/auth/login", status_code=303)  # type: ignore[return-value]

    user_id = payload.get("user_id")
    user = await user_repository.get_user_by_id(user_id)

    if not user:
        if _is_api_request(request):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
        return RedirectResponse(url="/auth/login", status_code=303)  # type: ignore[return-value]

    return user


async def require_admin(request: Request) -> dict:
    """Requer que o usuário seja administrador"""
    user = await get_current_user(request)

    # Se get_current_user retornou um RedirectResponse, propaga
    if isinstance(user, RedirectResponse):
        return user  # type: ignore[return-value]

    if not user.get("is_admin"):
        if _is_api_request(request):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado: requer privilégios de administrador")
        return RedirectResponse(url="/auth/login", status_code=303)  # type: ignore[return-value]

    return user


async def require_approved_user(request: Request) -> dict:
    """Requer que o usuário esteja aprovado"""
    user = await get_current_user(request)

    # Se get_current_user retornou um RedirectResponse, propaga
    if isinstance(user, RedirectResponse):
        return user  # type: ignore[return-value]

    # Admins sempre têm acesso
    if user.get("is_admin"):
        return user

    if not user.get("is_approved"):
        if _is_api_request(request):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado: conta não aprovada")
        return RedirectResponse(url="/auth/login", status_code=303)  # type: ignore[return-value]

    return user
