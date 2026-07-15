import pytest

from src.services.event_bus import EventBus, EventType


class TestEventBus:
    @pytest.fixture
    def bus(self):
        return EventBus()

    def test_subscribe_and_emit(self, bus):
        received = []
        bus.subscribe(EventType.PROGRESS_UPDATED, lambda e: received.append(e))
        bus.emit(EventType.PROGRESS_UPDATED, {"current": 1, "total": 5})
        assert len(received) == 1
        assert received[0].data == {"current": 1, "total": 5}

    def test_multiple_handlers(self, bus):
        received1 = []
        received2 = []
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received1.append(e))
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received2.append(e))
        bus.emit(EventType.DOCUMENT_PROCESSED, {"file": "test.pdf"})
        assert len(received1) == 1
        assert len(received2) == 1

    def test_unsubscribe(self, bus):
        received = []

        def handler(e):
            received.append(e)

        bus.subscribe(EventType.PROGRESS_UPDATED, handler)
        bus.unsubscribe(EventType.PROGRESS_UPDATED, handler)
        bus.emit(EventType.PROGRESS_UPDATED, {"current": 1})
        assert len(received) == 0

    def test_emit_wrong_event_type(self, bus):
        received = []
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received.append(e))
        bus.emit(EventType.PROGRESS_UPDATED, {"current": 1})
        assert len(received) == 0

    def test_emit_with_source(self, bus):
        received = []
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received.append(e))
        bus.emit(EventType.DOCUMENT_PROCESSED, {"file": "test.pdf"}, source="TestService")
        assert received[0].source == "TestService"

    def test_event_has_timestamp(self, bus):
        received = []
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received.append(e))
        bus.emit(EventType.DOCUMENT_PROCESSED, {"file": "test.pdf"})
        assert received[0].timestamp is not None

    def test_clear(self, bus):
        received = []
        bus.subscribe(EventType.PROGRESS_UPDATED, lambda e: received.append(e))
        bus.clear()
        bus.emit(EventType.PROGRESS_UPDATED, {"current": 1})
        assert len(received) == 0

    def test_event_is_frozen(self, bus):
        received = []
        bus.subscribe(EventType.DOCUMENT_PROCESSED, lambda e: received.append(e))
        bus.emit(EventType.DOCUMENT_PROCESSED, {"file": "test.pdf"})
        with pytest.raises(AttributeError):
            received[0].data = {"modified": True}
