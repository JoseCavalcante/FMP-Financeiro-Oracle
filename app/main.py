# app/main.py

import sys
import os
import time
import json
import logging
from contextlib import asynccontextmanager


current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.config import settings
from app.oracle_client import oracle_client
from app.repositories.users import user_repository
from app.routers import auth, admin, dashboard
from app.services.prices import price_service

# Logging configuration
logging.basicConfig(
    level=logging.INFO if settings.app_env == "production" else logging.DEBUG,
    format="%(asctime)s | %(levelname)-7s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ciclo de vida da aplicação (Startup e Shutdown)"""
    
    # Log de diagnóstico de ambiente (Seguro para Debug em Cloud)
    logger.info("--- DETECÇÃO DE VARIÁVEIS DE AMBIENTE ---")
    relevant_keys = ["ORACLE", "APP", "REDIS", "PORT", "RENDER", "DATABASE"]
    env_info = {}
    for k, v in os.environ.items():
        if any(key in k.upper() for key in relevant_keys):
            # Reduzir segredos
            if any(s in k.upper() for s in ["PASS", "SECRET", "KEY", "URL"]):
                 env_info[k] = "********"
            else:
                 env_info[k] = v
    
    logger.info(f"Variáveis relevantes: {json.dumps(env_info, indent=2)}")
    logger.info("-----------------------------------------")

    banner = """
============================================================
🚀 Iniciando Antigravity Financial Oracle
============================================================
📊 Ambiente: {}
🔌 Porta: {}
============================================================
""".format(settings.app_env, settings.app_port)
    
    print(banner) # Keep banner on stdout for visibility
    
    logger.info("Inicializando banco de dados Oracle...")
    try:
        await oracle_client.initialize_tables()
        logger.info("Tabelas do banco de dados verificadas.")
    except Exception as e:
        logger.error(f"Erro crítico ao inicializar tabelas: {e}")
    
    # Verificação de Admin
    logger.info("Validando usuário administrador...")
    try:
        admin_email = settings.app_admin_mail
        admin_pass = settings.app_admin_pwd
        
        existing_admin = await user_repository.get_user_by_email(admin_email)
        
        if not existing_admin:
            user_id = await user_repository.create_user(
                email=admin_email,
                password=admin_pass,
                is_admin=True,
                is_approved=True
            )
            if user_id:
                logger.info(f"Usuário administrador criado: {admin_email}")
        else:
            logger.info(f"Usuário administrador ok: {admin_email}")
    except Exception as e:
        logger.error(f"Erro ao validar admin: {e}")
        
    yield
    
    # Shutdown
    logger.info("Encerrando aplicação...")
    await price_service.close()
    await oracle_client.close()
    logger.info("Conexões encerradas.")


# Cria instância do FastAPI
app = FastAPI(
    title="Antigravity Financial Oracle",
    description="Plataforma de análise financeira com Oracle Database",
    version="2.1.0",
    lifespan=lifespan
)

# Monta arquivos estáticos
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")


# Middleware para tratamento de exceções
@app.middleware("http")
async def error_handler(request: Request, call_next):
    """Middleware para capturar erros e redirecionar apropriadamente"""
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        logger.exception(f"Erro não tratado capturado pelo middleware: {e}")
        
        # Se for erro de autenticação em endpoint de API, retorna JSON
        if request.url.path.startswith("/api/"):
             return JSONResponse(
                status_code=401,
                content={"detail": "Não autenticado ou sessão expirada"}
            )
            
        # Para navegação comum, redireciona para login se for erro de auth
        if "401" in str(e) or "Não autenticado" in str(e):
            return RedirectResponse(url="/auth/login", status_code=303)
            
        # Erro genérico
        return JSONResponse(
            status_code=500,
            content={"detail": "Ocorreu um erro interno no servidor"}
        )


# Inclui routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(dashboard.router)


@app.get("/")
async def root():
    """Rota raiz - redireciona para login"""
    return RedirectResponse(url="/auth/login")

@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    db_status = "ok"
    try:
        # Tenta uma query simples para validar o pool
        await oracle_client.fetch_one("SELECT 1 FROM DUAL")
    except Exception:
        db_status = "error"

    return {
        "status": "healthy",
        "database": db_status,
        "environment": settings.app_env,
        "version": "2.1.0"
    }


# Permite rodar diretamente com python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.app_port,
        reload=(settings.app_env == "dev")
    )
