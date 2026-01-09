from fastapi import FastAPI
from typing import List
from uuid import UUID

from models import Instrument, Order, Trade, PortfolioHolding, OrderRequest
from storage import instruments, trades, portfolio
from services import place_order, get_order
from fastapi.exceptions import RequestValidationError
from exceptions import validation_exception_handler


app = FastAPI(
    title="Bajaj Broking – Trading API SDK",
    description="""
### 📈 Simulated Trading Backend (Campus Hiring Assignment)

This SDK provides a simplified simulation of a trading platform inspired by
real-world stock broking systems.

#### Core Capabilities
- Fetch tradable financial instruments
- Place BUY / SELL orders
- Support for MARKET and LIMIT orders
- Immediate execution simulation
- View executed trades
- Fetch portfolio holdings

#### Technical Notes
- Authentication is mocked (single user)
- In-memory data storage
- No real market connectivity

Designed for **Backend Engineering Evaluation**
""",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)



app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

# Instruments APIs

@app.get(
    "/api/v1/instruments",
    response_model=List[Instrument],
    tags=["Instruments"]
)
def fetch_instruments():
    return instruments



# Orders APIs

@app.post(
    "/api/v1/orders",
    response_model=Order,
    tags=["Orders"]
)
def create_order(order: OrderRequest):
    return place_order(order)


@app.get(
    "/api/v1/orders/{order_id}",
    response_model=Order,
    tags=["Orders"]
)
def fetch_order(order_id: UUID):
    return get_order(order_id)



# Trades APIs

@app.get(
    "/api/v1/trades",
    response_model=List[Trade],
    tags=["Trades"]
)
def fetch_trades():
    return trades



# Portfolio APIs

@app.get(
    "/api/v1/portfolio",
    response_model=List[PortfolioHolding],
    tags=["Portfolio"]
)
def fetch_portfolio():
    return list(portfolio.values())
