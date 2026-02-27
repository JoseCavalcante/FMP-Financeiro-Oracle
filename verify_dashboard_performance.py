import asyncio
import time
import sys
import os

# Adiciona o diretório pai ao path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from app.services.prices import price_service

async def measure_performance():
    symbols = ["AAPL", "AMZN", "MSFT", "TSLA", "BTCUSD"]
    days = 180
    
    print(f"🚀 Iniciando medição de performance para {len(symbols)} símbolos ({days} dias)...")
    
    start_time = time.time()
    
    # Busca dados
    data = await price_service.get_multiple_normalized_prices(symbols, days)
    
    end_time = time.time()
    duration = end_time - start_time
    
    print("\n" + "="*60)
    print(f"📊 RESULTADO DA MEDIÇÃO")
    print("="*60)
    print(f"Símbolos buscados: {', '.join(symbols)}")
    print(f"Tempo total: {duration:.2f} segundos")
    print(f"Média por símbolo: {duration / len(symbols):.2f} segundos")
    
    # Verifica se os dados estão corretos
    for symbol in symbols:
        price_list = data.get(symbol, [])
        status = "✅ OK" if len(price_list) > 0 else "❌ FALHOU"
        print(f"  {symbol}: {len(price_list)} registros {status}")
    
    print("="*60 + "\n")
    
    # Fecha o cliente
    await price_service.close()

if __name__ == "__main__":
    asyncio.run(measure_performance())
