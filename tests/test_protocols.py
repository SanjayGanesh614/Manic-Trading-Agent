from protocols import MessageBus, Message


def test_message_routing_and_history():
    bus = MessageBus()
    bus.register("strategy")
    m = Message(sender="market", recipient="strategy", type="analysis_signal", payload={"a": 1})
    bus.send(m)
    items = bus.receive_all("strategy")
    assert len(items) == 1
    assert items[0].payload["a"] == 1
    assert len(bus.history) == 1

