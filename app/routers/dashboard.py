# app/routers/dashboard.py

from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from typing import List
from app.dependencies import get_current_user, require_approved_user
from app.services.prices import price_service


router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")


# Símbolos disponíveis
AVAILABLE_SYMBOLS = {
    "Ações": ["AAPL", "AMZN", "MSFT", "TSLA"],
    "Forex": ["EURUSD", "GBPUSD", "USDCAD"],
    "Cripto": ["BTCUSD", "ETHUSD", "USDTUSD"]
}


@router.get("", response_class=HTMLResponse)
async def dashboard_page(request: Request, current_user: dict = Depends(require_approved_user)):
    """Página principal do dashboard do usuário"""
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "current_user": current_user,
            "symbols": AVAILABLE_SYMBOLS
        }
    )


@router.get("/api/prices")
async def get_prices(
    symbols: List[str] = Query(...),
    days: int = Query(365, ge=1, le=365),
    current_user: dict = Depends(require_approved_user)
):
    """
    API endpoint para obter preços normalizados de múltiplos símbolos
    
    Query params:
        symbols: Lista de símbolos (ex: ?symbols=AAPL&symbols=MSFT)
        days: Número de dias de histórico (padrão: 365)
    """
    
    # Valida símbolos
    all_symbols = [s for category in AVAILABLE_SYMBOLS.values() for s in category]
    invalid_symbols = [s for s in symbols if s not in all_symbols]
    
    if invalid_symbols:
        return JSONResponse(
            status_code=400,
            content={"error": f"Símbolos inválidos: {', '.join(invalid_symbols)}"}
        )
    
    # Busca dados normalizados
    data = await price_service.get_multiple_normalized_prices(symbols, days)
    
    return JSONResponse(content=data)
