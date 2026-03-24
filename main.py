import os
import random
from typing import Final

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field


class GoldPriceResponse(BaseModel):
    grams: float = Field(..., description="Requested weight in grams")
    unit_price: float = Field(..., description="Randomized price per gram")
    total_price: float = Field(..., description="Total gold price for requested grams")
    currency: str = Field(..., description="Currency code for prices")


app = FastAPI(
    title="Gold Price API",
    description="Returns a randomized gold price for a given gram input.",
    version="1.0.0",
)


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise RuntimeError(f"Invalid float value for {name}: {value}") from exc


def _env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    return value if value else default


DEFAULT_MIN_PRICE_PER_GRAM: Final[float] = 55.0
DEFAULT_MAX_PRICE_PER_GRAM: Final[float] = 75.0
DEFAULT_CURRENCY: Final[str] = "USD"


@app.get("/gold/price", response_model=GoldPriceResponse)
def get_gold_price(
    grams: float = Query(..., gt=0, description="Weight of gold in grams")
) -> GoldPriceResponse:
    min_price = _env_float("GOLD_MIN_PRICE_PER_GRAM", DEFAULT_MIN_PRICE_PER_GRAM)
    max_price = _env_float("GOLD_MAX_PRICE_PER_GRAM", DEFAULT_MAX_PRICE_PER_GRAM)
    currency = _env_str("GOLD_CURRENCY", DEFAULT_CURRENCY)

    if min_price <= 0 or max_price <= 0:
        raise HTTPException(
            status_code=500,
            detail="Configured gold price bounds must be positive.",
        )
    if min_price > max_price:
        raise HTTPException(
            status_code=500,
            detail="GOLD_MIN_PRICE_PER_GRAM cannot be greater than GOLD_MAX_PRICE_PER_GRAM.",
        )

    unit_price = round(random.uniform(min_price, max_price), 2)
    total_price = round(grams * unit_price, 2)

    return GoldPriceResponse(
        grams=grams,
        unit_price=unit_price,
        total_price=total_price,
        currency=currency,
    )
