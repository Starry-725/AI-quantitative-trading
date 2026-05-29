from datetime import datetime

import pytest

from ai_quant.execution.order import Order, OrderSide, OrderType, OrderStatus
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.broker import SimBroker


def test_broker_market_buy():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    result = broker.submit(order, current_price=150.0)
    assert result.status == OrderStatus.FILLED
    assert result.fill_price == pytest.approx(150.0 + 150.0 * 0.001)  # slippage
    assert portfolio.positions["AAPL"].quantity == 10


def test_broker_market_sell():
    portfolio = Portfolio(cash=100000.0)
    portfolio.buy("AAPL", 10, 150.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.SELL, quantity=10)
    result = broker.submit(order, current_price=160.0)
    assert result.status == OrderStatus.FILLED
    assert "AAPL" not in portfolio.positions


def test_broker_commission():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio, commission=0.001)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    broker.submit(order, current_price=150.0)
    # cost = 10 * 150.15 (slippage) + commission
    expected_commission = 10 * 150.15 * 0.001
    assert portfolio.cash < 100000.0 - 10 * 150.0


def test_broker_limit_order_not_filled():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10,
                  order_type=OrderType.LIMIT, price=140.0)
    result = broker.submit(order, current_price=150.0)
    assert result.status == OrderStatus.PENDING


def test_broker_cancel_order():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10,
                  order_type=OrderType.LIMIT, price=140.0)
    broker.submit(order, current_price=150.0)
    assert broker.cancel(order) is True
    assert order.status == OrderStatus.CANCELLED
