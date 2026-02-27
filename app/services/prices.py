import httpx
import asyncio
import logging
from typing import List, Dict, Any
from app.config import settings
from app.repositories.prices import price_repository

logger = logging.getLogger(__name__)


class PriceService:
    """Serviço para buscar e processar dados de preços da FMP API (async)"""

    def __init__(self):
        self.api_key = settings.fmp_api_key
        self.base_url = "https://financialmodelingprep.com/stable/historical-price-eod/full"
        self._client = None

    async def get_client(self) -> httpx.AsyncClient:
        """Retorna uma instância persistente do AsyncClient"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def fetch_eod_close(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """
        Busca dados históricos de fechamento da API FMP de forma assíncrona.
        Retorna lista vazia se a FMP API key não estiver configurada.
        """
        if not self.api_key:
            logger.warning(f"FMP_API_KEY não configurada — pulando atualização de {symbol}")
            return []

        try:
            client = await self.get_client()
            response = await client.get(
                self.base_url,
                params={
                    "symbol": symbol,
                    "timeseries": days,
                    "apikey": self.api_key
                }
            )
            response.raise_for_status()
            data = response.json()

            # A API pode retornar lista direta ou objeto com 'historical'
            hist = data if isinstance(data, list) else data.get("historical", [])

            prices = []
            for item in hist:
                date = item.get("date")
                close = item.get("close")
                if date is None or close is None:
                    continue
                prices.append({
                    "symbol": symbol,
                    "date": date,
                    "close": float(close)
                })

            return prices

        except httpx.HTTPError as e:
            logger.error(f"Erro HTTP ao buscar dados da FMP para {symbol}: {e}")
            return []
        except Exception as e:
            logger.error(f"Erro inesperado ao buscar dados da FMP para {symbol}: {e}")
            return []

    async def update_symbol_if_needed(self, symbol: str) -> bool:
        """Atualiza dados de um símbolo se necessário (async)"""
        if not await price_repository.needs_update(symbol):
            return True

        logger.info(f"⟳ Atualizando dados de {symbol}...")
        prices = await self.fetch_eod_close(symbol, days=365)

        if not prices:
            return False

        return await price_repository.bulk_insert_prices(prices)

    async def get_normalized_prices(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """Retorna série de preços normalizada (async)"""
        await self.update_symbol_if_needed(symbol)

        prices = await price_repository.get_prices(symbol, days)

        if not prices:
            return []

        base_price = prices[0]["close"]
        if base_price == 0:
            logger.warning(f"Preço base zero para {symbol}, normalizacão ignorada")
            return []

        return [
            {
                "date": price["date"],
                "value": round((price["close"] / base_price) * 100, 2)
            }
            for price in prices
        ]

    async def get_multiple_normalized_prices(self, symbols: List[str], days: int = 365) -> Dict[str, List[Dict[str, Any]]]:
        """Retorna séries normalizadas para múltiplos símbolos em paralelo (async)"""
        tasks = [self.get_normalized_prices(symbol, days) for symbol in symbols]
        responses = await asyncio.gather(*tasks)
        return {symbol: normalized for symbol, normalized in zip(symbols, responses)}

    async def close(self):
        """Fecha o cliente HTTP"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None


# Instância global do serviço
price_service = PriceService()
