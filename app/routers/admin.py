# app/routers/admin.py

from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.repositories.users import user_repository
from app.dependencies import get_current_user, require_admin


router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
async def admin_dashboard(request: Request, current_user: dict = Depends(require_admin)):
    """Painel administrativo principal"""
    
    # Busca usuários pendentes e todos os usuários
    pending_users = await user_repository.get_pending_users()
    all_users = await user_repository.get_all_users()
    
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "current_user": current_user,
            "pending_users": pending_users,
            "all_users": all_users
        }
    )


@router.post("/approve/{user_id}")
async def approve_user(user_id: int, current_user: dict = Depends(require_admin)):
    """Aprova um usuário pendente"""
    
    success = await user_repository.approve_user(user_id)
    
    if success:
        return RedirectResponse(url="/admin?success=Usuário aprovado com sucesso", status_code=303)
    else:
        return RedirectResponse(url="/admin?error=Erro ao aprovar usuário", status_code=303)


@router.post("/reject/{user_id}")
async def reject_user(user_id: int, current_user: dict = Depends(require_admin)):
    """Rejeita e remove um usuário pendente"""
    
    success = await user_repository.reject_user(user_id)
    
    if success:
        return RedirectResponse(url="/admin?success=Usuário rejeitado", status_code=303)
    else:
        return RedirectResponse(url="/admin?error=Erro ao rejeitar usuário", status_code=303)
