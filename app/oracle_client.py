# app/oracle_client.py

import asyncio
import logging
from typing import Any, Dict, List, Optional
import oracledb
from app.config import settings

logger = logging.getLogger(__name__)

class OracleClient:
    """Cliente para interagir com Oracle XE via driver oracledb (async via thread pool)"""

    def __init__(self):
        self._pool: Optional[oracledb.AsyncConnectionPool] = None

    @property
    def dsn(self) -> str:
        return f"{settings.oracle_host}:{settings.oracle_port}/{settings.oracle_service}"

    async def get_pool(self) -> oracledb.AsyncConnectionPool:
        """Retorna (ou cria) o pool de conexões com lógica de retry"""
        if self._pool is not None:
            return self._pool

        max_retries = 12
        retry_delay = 10  # segundos

        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Tentativa {attempt}/{max_retries}: Conectando ao Oracle em {self.dsn}...")
                pool = oracledb.create_pool_async(
                    user=settings.oracle_app_user,
                    password=settings.oracle_app_password,
                    dsn=self.dsn,
                    min=1,
                    max=5,
                    increment=1,
                )
                # O pool_async é preguiçoso — testa a conexão efetivamente
                async with pool.acquire() as conn:
                    logger.info("✓ Conexão com Oracle XE estabelecida com sucesso!")
                # Só atribui ao atributo após a conexão de teste passar
                self._pool = pool
                return self._pool
            except Exception as e:
                logger.warning(f"⚠️ Falha na tentativa {attempt}: {e}")
                if attempt < max_retries:
                    logger.info(f"Aguardando {retry_delay}s para próxima tentativa...")
                    await asyncio.sleep(retry_delay)
                else:
                    logger.error("❌ Esgotadas as tentativas de conexão com o Oracle.")
                    raise

        return self._pool  # type: ignore

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------

    def _to_dict(self, cursor: oracledb.AsyncCursor, row: tuple) -> Dict[str, Any]:
        """Converte uma linha de resultado em dicionário com chaves em lowercase"""
        columns = [col[0].lower() for col in cursor.description]
        return dict(zip(columns, row))

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------

    async def fetch_all(self, sql: str, params: Optional[List[Any]] = None) -> List[Dict[str, Any]]:
        """Executa query SELECT e retorna todos os resultados"""
        pool = await self.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(sql, params or [])
                rows = await cur.fetchall()
                if not rows:
                    return []
                return [self._to_dict(cur, row) for row in rows]

    async def fetch_one(self, sql: str, params: Optional[List[Any]] = None) -> Optional[Dict[str, Any]]:
        """Executa query SELECT e retorna o primeiro resultado"""
        pool = await self.get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(sql, params or [])
                row = await cur.fetchone()
                if row is None:
                    return None
                return self._to_dict(cur, row)

    async def execute(self, sql: str, params: Optional[List[Any]] = None) -> bool:
        """Executa INSERT / UPDATE / DELETE / DDL"""
        pool = await self.get_pool()
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cur:
                    await cur.execute(sql, params or [])
                await conn.commit()
            return True
        except Exception as e:
            logger.error(f"Erro ao executar SQL Oracle: {e}")
            return False

    async def execute_batch(self, queries: List[Dict[str, Any]]) -> bool:
        """Executa múltiplos comandos em uma única conexão/transação"""
        if not queries:
            return True

        pool = await self.get_pool()
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cur:
                    for query in queries:
                        await cur.execute(query["sql"], query.get("params") or [])
                await conn.commit()
            return True
        except Exception as e:
            logger.error(f"Erro no execute_batch Oracle: {e}")
            return False

    async def initialize_tables(self) -> bool:
        """Cria as tabelas necessárias se não existirem"""

        # Oracle não tem CREATE TABLE IF NOT EXISTS — usa bloco PL/SQL
        ddl_users = """
        BEGIN
            EXECUTE IMMEDIATE '
                CREATE TABLE users (
                    id            NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    email         VARCHAR2(255) UNIQUE NOT NULL,
                    password_hash VARCHAR2(255) NOT NULL,
                    is_admin      NUMBER(1) DEFAULT 0 NOT NULL,
                    is_approved   NUMBER(1) DEFAULT 0 NOT NULL,
                    created_at    TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL
                )
            ';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
        """

        ddl_prices = """
        BEGIN
            EXECUTE IMMEDIATE '
                CREATE TABLE prices (
                    id         NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    symbol     VARCHAR2(20) NOT NULL,
                    date_val   DATE NOT NULL,
                    close_val  NUMBER(15,4) NOT NULL,
                    created_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
                    CONSTRAINT uq_prices UNIQUE (symbol, date_val)
                )
            ';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
        """

        try:
            success_users = await self.execute(ddl_users)
            if success_users:
                logger.info("✓ Tabela 'users' criada/verificada")
            else:
                logger.error("✗ Erro ao criar/verificar tabela 'users'")
                return False

            success_prices = await self.execute(ddl_prices)
            if success_prices:
                logger.info("✓ Tabela 'prices' criada/verificada")
            else:
                logger.error("✗ Erro ao criar/verificar tabela 'prices'")
                return False

            return True
        except Exception as e:
            logger.error(f"✗ Erro inesperado ao inicializar tabelas Oracle: {e}")
            return False

    async def close(self):
        """Fecha o pool de conexões"""
        if self._pool:
            await self._pool.close()
            self._pool = None


# Instância global
oracle_client = OracleClient()
