from ai_quant.core.event import EventBus, EventType


def test_event_subscribe_and_emit():
    bus = EventBus()
    received = []
    bus.on(EventType.BAR, lambda e: received.append(e))
    bus.emit(EventType.BAR, {"symbol": "AAPL"})
    assert len(received) == 1
    assert received[0]["symbol"] == "AAPL"


def test_event_multiple_subscribers():
    bus = EventBus()
    a, b = [], []
    bus.on(EventType.BAR, lambda e: a.append(e))
    bus.on(EventType.BAR, lambda e: b.append(e))
    bus.emit(EventType.BAR, {})
    assert len(a) == 1
    assert len(b) == 1


def test_event_unsubscribe():
    bus = EventBus()
    received = []
    handler = lambda e: received.append(e)
    bus.on(EventType.BAR, handler)
    bus.off(EventType.BAR, handler)
    bus.emit(EventType.BAR, {})
    assert len(received) == 0
