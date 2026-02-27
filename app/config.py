# app/config.py

import os
import logging
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente"""

    # Oracle Database
    oracle_host: str = "localhost"
    oracle_port: int = 1521
    oracle_service: str = "XEPDB1"
    oracle_app_user: str = "antigravity"
    oracle_app_password: str = ""

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Financial Modeling Prep
    fmp_api_key: str = ""

    # Application
    app_port: int = int(os.getenv("PORT", 8000))
    app_env: str = "dev"

    # Campos obrigatórios em produção — sem defaults por segurança
    app_secret_key: str
    app_admin_mail: str = "admin@admin.com"
    app_admin_pwd: str

    # Configuração do Pydantic Settings
    model_config = SettingsConfigDict(
        env_file=".env" if not os.getenv("RENDER") and os.getenv("APP_ENV") != "production" else None,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )


# Instância global de configurações
settings = Settings()

# Log de diagnóstico (apenas fora de produção)
if settings.app_env != "production":
    print(f"\n--- DIAGNÓSTICO DE CONFIGURAÇÃO ---")
    print(f"Ambiente: {settings.app_env}")
    print(f"Oracle Host: {settings.oracle_host}")
    print(f"Oracle Port: {settings.oracle_port}")
    redis_display = settings.redis_url.split('@')[-1] if '@' in settings.redis_url else settings.redis_url
    print(f"Redis URL: {redis_display}")
    print(f"-----------------------------------\n")
