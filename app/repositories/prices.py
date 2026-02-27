# app/repositories/prices.py

import asyncio
import logging
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from app.oracle_client import oracle_client

logger = logging.getLogger(__name__)


class PriceRepository:
    """Repositório para operações com preços no Oracle"""

    async def get_latest_date(self, symbol: str) -> Optional[str]:
        """Retorna a data mais recente armazenada para um símbolo"""
        sql = "SELECT MAX(date_val) AS latest_date FROM prices WHERE symbol = :1"
        try:
            result = await oracle_client.fetch_one(sql, [symbol])
            return result["latest_date"].isoformat() if result and result.get("latest_date") else None
        except Exception as e:
            logger.error(f"Erro ao buscar última data para {symbol}: {e}")
            return None

    async def needs_update(self, symbol: str) -> bool:
        """Verifica se os dados de um símbolo precisam ser atualizados"""
        latest_date = await self.get_latest_date(symbol)

        if not latest_date:
            return True

        try:
            latest = datetime.fromisoformat(latest_date.replace('Z', '+00:00'))
            today = datetime.utcnow()
            return latest.date() < today.date()
        except Exception as e:
            logger.warning(f"Erro ao verificar necessidade de atualização para {symbol}: {e}")
            return True

    async def bulk_insert_prices(self, prices_data: List[Dict[str, Any]]) -> bool:
        """
        Insere múltiplos registros de preços usando MERGE INTO (Oracle).
        Equivalente ao INSERT OR IGNORE do SQLite.
        """
        if not prices_data:
            return True

        merge_sql = """
        MERGE INTO prices tgt
        USING (SELECT :1 AS symbol, TO_DATE(:2, 'YYYY-MM-DD') AS date_val, :3 AS close_val FROM DUAL) src
        ON (tgt.symbol = src.symbol AND tgt.date_val = src.date_val)
        WHEN NOT MATCHED THEN
            INSERT (symbol, date_val, close_val)
            VALUES (src.symbol, src.date_val, src.close_val)
        """

        all_queries = []
        for price in prices_data:
            date_str = price["date"][:10] if len(price["date"]) > 10 else price["date"]
            all_queries.append({
                "sql": merge_sql,
                "params": [price["symbol"], date_str, price["close"]]
            })

        chunk_size = 100
        for i in range(0, len(all_queries), chunk_size):
            chunk = all_queries[i:i + chunk_size]
            try:
                success = await oracle_client.execute_batch(chunk)
                if not success:
                    logger.warning(f"Batch de {i} a {i + chunk_size} falhou para bulk_insert_prices")
            except Exception as e:
                logger.error(f"Erro no bulk_insert_prices (batch {i}): {e}")
                return False

        return True

    async def get_prices(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """Retorna série histórica de preços para um símbolo"""
        cutoff = (date.today() - timedelta(days=days)).isoformat()
        sql = """
        SELECT date_val AS "date", close_val AS "close"
        FROM prices
        WHERE symbol = :1
          AND date_val >= TO_DATE(:2, 'YYYY-MM-DD')
        ORDER BY date_val ASC
        """
        try:
            results = await oracle_client.fetch_all(sql, [symbol, cutoff])
            for r in results:
                if hasattr(r.get("date"), "isoformat"):
                    r["date"] = r["date"].isoformat()
            return results
        except Exception as e:
            logger.error(f"Erro ao buscar preços de {symbol}: {e}")
            return []

    async def get_multiple_prices(self, symbols: List[str], days: int = 365) -> Dict[str, List[Dict[str, Any]]]:
        """Retorna séries históricas para múltiplos símbolos em paralelo"""
        tasks = [self.get_prices(symbol, days) for symbol in symbols]
        responses = await asyncio.gather(*tasks)
        return {symbol: prices for symbol, prices in zip(symbols, responses)}


# Instância global do repositório
price_repository = PriceRepository()
