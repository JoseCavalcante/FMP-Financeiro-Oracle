# app/rate_limit.py

import redis.asyncio as redis
import time
from typing import Optional, Tuple
from app.config import settings


class RateLimiter:
    """Controle de rate limiting usando Redis (Async)"""
    
    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        self.max_attempts = 5  # Máximo de tentativas
        self.window_seconds = 900  # 15 minutos em segundos
    
    def _get_key(self, identifier: str, prefix: str = "login") -> str:
        """Gera chave Redis para o identificador"""
        return f"rate_limit:{prefix}:{identifier}"
    
    async def check_and_increment(self, identifier: str) -> Tuple[bool, Optional[int]]:
        """
        Verifica se o identificador está bloqueado e incrementa contador (Async)
        
        Args:
            identifier: IP ou email do usuário
            
        Returns:
            Tupla (is_allowed, seconds_remaining)
            - is_allowed: True se pode tentar, False se bloqueado
            - seconds_remaining: Segundos até desbloquear (None se permitido)
        """
        key = self._get_key(identifier)
        
        try:
            # Obtém número atual de tentativas
            attempts = await self.redis_client.get(key)
            
            if attempts is None:
                # Primeira tentativa - cria contador
                await self.redis_client.setex(key, self.window_seconds, 1)
                return True, None
            
            attempts = int(attempts)
            
            if attempts >= self.max_attempts:
                # Bloqueado - retorna tempo restante
                ttl = await self.redis_client.ttl(key)
                return False, ttl if ttl > 0 else self.window_seconds
            
            # Incrementa contador
            await self.redis_client.incr(key)
            return True, None
            
        except redis.RedisError as e:
            print(f"Erro no Redis: {e}")
            # Em caso de erro no Redis, permite a tentativa
            return True, None
    
    async def reset(self, identifier: str):
        """
        Reseta o contador para um identificador (após login bem-sucedido) (Async)
        
        Args:
            identifier: IP ou email do usuário
        """
        key = self._get_key(identifier)
        try:
            await self.redis_client.delete(key)
        except redis.RedisError as e:
            print(f"Erro ao resetar rate limit: {e}")
    
    async def get_remaining_attempts(self, identifier: str) -> int:
        """
        Retorna número de tentativas restantes (Async)
        
        Args:
            identifier: IP ou email do usuário
            
        Returns:
            Número de tentativas restantes
        """
        key = self._get_key(identifier)
        try:
            attempts = await self.redis_client.get(key)
            if attempts is None:
                return self.max_attempts
            return max(0, self.max_attempts - int(attempts))
        except redis.RedisError:
            return self.max_attempts


# Instância global do rate limiter
rate_limiter = RateLimiter()
