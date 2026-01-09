from uuid import uuid4
from fastapi import HTTPException, status

from models import (
    OrderRequest,
    Order,
    Trade,
    PortfolioHolding,
    OrderStatus
)
from storage import instruments, orders, trades, portfolio
from logger import logger


def get_instrument(symbol: str):
    """
    Fetch instrument details by symbol
    """
    for instrument in instruments:
        if instrument.symbol == symbol:
            return instrument
    return None


def place_order(order_req: OrderRequest) -> Order:
    """
    Places a new BUY/SELL order and simulates immediate execution
    """
    logger.info(f"Received order request: {order_req}")

    # Validations
    if order_req.quantity <= 0:
        logger.warning("Order rejected: Quantity <= 0")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity must be greater than 0"
        )

    if order_req.orderStyle == "LIMIT" and order_req.price is None:
        logger.warning("Order rejected: LIMIT order without price")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Price is mandatory for LIMIT orders"
        )

    instrument = get_instrument(order_req.symbol)
    if not instrument:
        logger.warning(f"Order rejected: Instrument {order_req.symbol} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instrument not found"
        )

    # Order Creation
    order_id = uuid4()
    order = Order(
        orderId=order_id,
        symbol=order_req.symbol,
        orderType=order_req.orderType,
        orderStyle=order_req.orderStyle,
        quantity=order_req.quantity,
        price=order_req.price,
        status=OrderStatus.PLACED
    )

    logger.info(f"Order created: {order_id}")

    # Execution Simulation
    execution_price = (
        instrument.lastTradedPrice
        if order_req.orderStyle == "MARKET"
        else order_req.price
    )

    order.status = OrderStatus.EXECUTED

    trade = Trade(
        tradeId=uuid4(),
        orderId=order_id,
        symbol=order_req.symbol,
        quantity=order_req.quantity,
        price=execution_price
    )

    trades.append(trade)
    orders[order_id] = order

    logger.info(
        f"Order executed | OrderID={order_id} "
        f"| Symbol={order_req.symbol} "
        f"| Qty={order_req.quantity} "
        f"| Price={execution_price}"
    )

    # Portfolio Update
    holding = portfolio.get(order_req.symbol)

    if holding:
        total_quantity = holding.quantity + order_req.quantity
        new_avg_price = (
            (holding.averagePrice * holding.quantity +
             execution_price * order_req.quantity)
            / total_quantity
        )

        holding.quantity = total_quantity
        holding.averagePrice = new_avg_price
        holding.currentValue = total_quantity * instrument.lastTradedPrice

        logger.info(
            f"Updated portfolio holding for {order_req.symbol} | "
            f"Qty={holding.quantity} | AvgPrice={holding.averagePrice}"
        )
    else:
        portfolio[order_req.symbol] = PortfolioHolding(
            symbol=order_req.symbol,
            quantity=order_req.quantity,
            averagePrice=execution_price,
            currentValue=order_req.quantity * instrument.lastTradedPrice
        )

        logger.info(f"New portfolio holding created for {order_req.symbol}")

    return order


def get_order(order_id):
    """
    Fetch order details by order ID
    """
    logger.info(f"Fetching order status for OrderID={order_id}")

    order = orders.get(order_id)
    if not order:
        logger.warning(f"Order not found: {order_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return order
