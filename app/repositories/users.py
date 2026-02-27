# app/repositories/users.py

import logging
from typing import Optional, List, Dict, Any
from app.oracle_client import oracle_client
from app.auth import hash_password

logger = logging.getLogger(__name__)


class UserRepository:
    """Repositório para operações com usuários no Oracle (async)"""

    async def create_user(self, email: str, password: str, is_admin: bool = False, is_approved: bool = False) -> Optional[int]:
        """Cria um novo usuário — created_at usa DEFAULT SYSTIMESTAMP do Oracle"""
        password_hash = hash_password(password)

        sql = """
        INSERT INTO users (email, password_hash, is_admin, is_approved)
        VALUES (:1, :2, :3, :4)
        """
        try:
            await oracle_client.execute(sql, [email, password_hash, int(is_admin), int(is_approved)])
            user = await self.get_user_by_email(email)
            return user["id"] if user else None
        except Exception as e:
            logger.error(f"Erro ao criar usuário: {e}")
            return None

    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Busca usuário por email"""
        sql = "SELECT id, email, password_hash, is_admin, is_approved, created_at FROM users WHERE email = :1"
        try:
            return await oracle_client.fetch_one(sql, [email])
        except Exception as e:
            logger.error(f"Erro ao buscar usuário por email: {e}")
            return None

    async def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Busca usuário por ID"""
        sql = "SELECT id, email, password_hash, is_admin, is_approved, created_at FROM users WHERE id = :1"
        try:
            return await oracle_client.fetch_one(sql, [user_id])
        except Exception as e:
            logger.error(f"Erro ao buscar usuário por ID {user_id}: {e}")
            return None

    async def get_pending_users(self) -> List[Dict[str, Any]]:
        """Retorna lista de usuários pendentes de aprovação"""
        sql = "SELECT id, email, created_at FROM users WHERE is_approved = 0 AND is_admin = 0 ORDER BY created_at DESC"
        try:
            return await oracle_client.fetch_all(sql)
        except Exception as e:
            logger.error(f"Erro ao buscar usuários pendentes: {e}")
            return []

    async def get_all_users(self) -> List[Dict[str, Any]]:
        """Retorna todos os usuários"""
        sql = "SELECT id, email, is_admin, is_approved, created_at FROM users ORDER BY created_at DESC"
        try:
            return await oracle_client.fetch_all(sql)
        except Exception as e:
            logger.error(f"Erro ao buscar todos os usuários: {e}")
            return []

    async def approve_user(self, user_id: int) -> bool:
        """Aprova um usuário"""
        sql = "UPDATE users SET is_approved = 1 WHERE id = :1"
        try:
            return await oracle_client.execute(sql, [user_id])
        except Exception as e:
            logger.error(f"Erro ao aprovar usuário {user_id}: {e}")
            return False

    async def reject_user(self, user_id: int) -> bool:
        """Remove um usuário (rejeita cadastro)"""
        sql = "DELETE FROM users WHERE id = :1"
        try:
            return await oracle_client.execute(sql, [user_id])
        except Exception as e:
            logger.error(f"Erro ao rejeitar usuário {user_id}: {e}")
            return False

    async def update_password(self, user_id: int, new_password: str) -> bool:
        """Atualiza a senha de um usuário"""
        password_hash = hash_password(new_password)
        sql = "UPDATE users SET password_hash = :1 WHERE id = :2"
        try:
            return await oracle_client.execute(sql, [password_hash, user_id])
        except Exception as e:
            logger.error(f"Erro ao atualizar senha do usuário {user_id}: {e}")
            return False


# Instância global do repositório
user_repository = UserRepository()
