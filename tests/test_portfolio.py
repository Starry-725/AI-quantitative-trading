from ai_quant.execution.portfolio import Portfolio, Position


def test_position_buy():
    pos = Position()
    pos.add(10, 100.0)
    assert pos.quantity == 10
    assert pos.avg_cost == 100.0


def test_position_average_cost():
    pos = Position()
    pos.add(10, 100.0)
    pos.add(10, 120.0)
    assert pos.quantity == 20
    assert pos.avg_cost == 110.0


def test_position_sell_partial():
    pos = Position()
    pos.add(20, 100.0)
    pos.remove(10)
    assert pos.quantity == 10


def test_position_sell_all():
    pos = Position()
    pos.add(10, 100.0)
    pos.remove(10)
    assert pos.quantity == 0
    assert pos.avg_cost == 0.0


def test_position_unrealized_pnl():
    pos = Position()
    pos.add(10, 100.0)
    assert pos.unrealized_pnl(110.0) == 100.0
    assert pos.unrealized_pnl(90.0) == -100.0


def test_portfolio_initial():
    p = Portfolio(cash=100000.0)
    assert p.cash == 100000.0
    assert p.positions == {}


def test_portfolio_buy():
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 150.0)
    assert p.cash == 98500.0
    assert p.positions["AAPL"].quantity == 10
    assert p.positions["AAPL"].avg_cost == 150.0


def test_portfolio_sell():
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 150.0)
    p.sell("AAPL", 10, 160.0)
    assert p.cash == 100100.0
    assert "AAPL" not in p.positions


def test_portfolio_total_value():
    p = Portfolio(cash=50000.0)
    p.buy("AAPL", 10, 100.0)  # cash = 49000, position = 1000
    total = p.total_value({"AAPL": 110.0})
    assert total == 50100.0  # 49000 + 10 * 110


def test_portfolio_insufficient_cash():
    p = Portfolio(cash=100.0)
    p.buy("AAPL", 10, 150.0)  # costs 1500, only have 100
    assert p.cash == 100.0
    assert "AAPL" not in p.positions


def test_portfolio_sell_without_position():
    p = Portfolio(cash=100000.0)
    p.sell("AAPL", 10, 150.0)  # no position, should be no-op
    assert p.cash == 100000.0
