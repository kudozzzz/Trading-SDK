from uuid import uuid4
from models import Instrument, Order, Trade, PortfolioHolding, OrderStatus

USER_ID = "demo_user"

instruments = [
    Instrument(symbol="TCS", exchange="NSE", instrumentType="EQ", lastTradedPrice=3500),
    Instrument(symbol="INFY", exchange="NSE", instrumentType="EQ", lastTradedPrice=1450),
    Instrument(symbol="RELIANCE", exchange="NSE", instrumentType="EQ", lastTradedPrice=2800),
]

orders = {}
trades = []
portfolio = {}
