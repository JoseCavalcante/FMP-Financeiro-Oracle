# app/routers/auth.py

from fastapi import APIRouter, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.repositories.users import user_repository
from app.auth import verify_password, create_access_token
from app.config import settings
from app.rate_limit import rate_limiter
import anyio


router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Página de login"""
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login")
async def login(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...)
):
    """Processa login do usuário"""
    
    # Obtém IP do cliente
    client_ip = request.client.host
    
    # Verifica rate limit por IP e email
    ip_allowed, ip_wait = await rate_limiter.check_and_increment(client_ip)
    email_allowed, email_wait = await rate_limiter.check_and_increment(email)
    
    if not ip_allowed or not email_allowed:
        wait_time = max(ip_wait or 0, email_wait or 0)
        minutes = wait_time // 60
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": f"Muitas tentativas de login. Tente novamente em {minutes} minutos."
            }
        )
    
    # Busca usuário
    user = await user_repository.get_user_by_email(email)
    
    # Verifica senha de forma não bloqueante (CPU-bound)
    password_correct = False
    if user:
        password_correct = await anyio.to_thread.run_sync(verify_password, password, user["password_hash"])

    if not user or not password_correct:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Email ou senha incorretos"
            }
        )
    
    # Verifica se está aprovado (admins não precisam de aprovação)
    if not user["is_admin"] and not user["is_approved"]:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Sua conta ainda não foi aprovada pelo administrador"
            }
        )
    
    # Login bem-sucedido - reseta rate limit
    await rate_limiter.reset(client_ip)
    await rate_limiter.reset(email)
    
    # Cria token JWT
    token = create_access_token({"user_id": user["id"], "email": user["email"]})
    
    # Redireciona baseado no tipo de usuário
    if user["is_admin"]:
        redirect_url = "/admin"
    else:
        redirect_url = "/dashboard"
    
    is_production = settings.app_env == "production"
    response = RedirectResponse(url=redirect_url, status_code=303)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=86400,  # 24 horas
        samesite="lax",
        secure=is_production  # HTTPS only in production
    )
    
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Página de registro"""
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    """Processa registro de novo usuário"""
    
    # Validações
    if password != confirm_password:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": "As senhas não coincidem"
            }
        )
    
    if len(password) < 8:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": "A senha deve ter no mínimo 8 caracteres"
            }
        )
    
    # Verifica se email já existe
    existing_user = await user_repository.get_user_by_email(email)
    if existing_user:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": "Este email já está cadastrado"
            }
        )
    
    # Cria usuário (não aprovado por padrão)
    user_id = await user_repository.create_user(email, password, is_admin=False, is_approved=False)
    
    if not user_id:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": "Erro ao criar conta. Tente novamente."
            }
        )
    
    # Sucesso
    return templates.TemplateResponse(
        "register.html",
        {
            "request": request,
            "success": "Conta criada com sucesso! Aguarde aprovação do administrador."
        }
    )


@router.get("/logout")
async def logout():
    """Faz logout do usuário"""
    response = RedirectResponse(url="/auth/login", status_code=303)
    response.delete_cookie("access_token")
    return response
