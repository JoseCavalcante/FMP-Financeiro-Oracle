# app/auth.py

import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from typing import Optional
from app.config import settings


# Contexto para hash de senhas usando bcrypt_sha256
pwd_context = CryptContext(
    schemes=["bcrypt_sha256"],
    default="bcrypt_sha256",
    deprecated="auto",
)


def hash_password(password: str) -> str:
    """
    Gera hash bcrypt de uma senha usando bcrypt_sha256

    bcrypt_sha256 automaticamente faz hash SHA256 da senha antes do bcrypt,
    evitando o limite de 72 bytes do bcrypt puro.
    """
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """Verifica se uma senha corresponde ao hash"""
    return pwd_context.verify(password, hashed)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Cria um token JWT com PyJWT

    Args:
        data: Dados a serem codificados no token
        expires_delta: Tempo de expiração (padrão: 24 horas)

    Returns:
        Token JWT codificado
    """
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=24))
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, settings.app_secret_key, algorithm="HS256")


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decodifica e valida um token JWT com PyJWT

    Args:
        token: Token JWT

    Returns:
        Dados decodificados ou None se inválido/expirado
    """
    try:
        payload = jwt.decode(token, settings.app_secret_key, algorithms=["HS256"])
        return payload
    except jwt.PyJWTError:
        return None
