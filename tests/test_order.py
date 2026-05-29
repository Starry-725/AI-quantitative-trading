from datetime import datetime
from ai_quant.execution.order import Order, OrderSide, OrderType, OrderStatus


def test_create_market_buy_order():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    assert order.symbol == "AAPL"
    assert order.side == OrderSide.BUY
    assert order.quantity == 10
    assert order.order_type == OrderType.MARKET
    assert order.price is None
    assert order.status == OrderStatus.PENDING
    assert order.fill_price is None
    assert order.fill_time is None


def test_create_limit_sell_order():
    order = Order(symbol="GOOGL", side=OrderSide.SELL, quantity=5,
                  order_type=OrderType.LIMIT, price=150.0)
    assert order.order_type == OrderType.LIMIT
    assert order.price == 150.0


def test_order_fill():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    fill_time = datetime(2024, 1, 15, 10, 30)
    order.fill(155.50, fill_time)
    assert order.status == OrderStatus.FILLED
    assert order.fill_price == 155.50
    assert order.fill_time == fill_time


def test_order_cancel():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    order.cancel()
    assert order.status == OrderStatus.CANCELLED


def test_order_cost():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    order.fill(150.0, datetime.now())
    assert order.cost == 1500.0
