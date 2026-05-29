from ai_quant.execution.order import Order, OrderSide
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.risk import RiskChecker


def test_risk_pass_normal_order():
    risk = RiskChecker(max_position_pct=1.0, max_loss_pct=0.5)
    p = Portfolio(cash=100000.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    assert risk.check(order, p, 100.0) is True


def test_risk_fail_position_too_large():
    risk = RiskChecker(max_position_pct=0.1)  # max 10%
    p = Portfolio(cash=100000.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=200)
    # 200 * 100 = 20000 > 10000 (10% of 100000)
    assert risk.check(order, p, 100.0) is False


def test_risk_fail_insufficient_cash():
    risk = RiskChecker()
    p = Portfolio(cash=100.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    # 10 * 100 = 1000 > 100
    assert risk.check(order, p, 100.0) is False


def test_risk_sell_always_allowed():
    risk = RiskChecker(max_position_pct=0.01)
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 100.0)
    order = Order(symbol="AAPL", side=OrderSide.SELL, quantity=10)
    assert risk.check(order, p, 100.0) is True
