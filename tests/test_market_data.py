from datetime import datetime, timezone, timedelta
from decimal import Decimal

import pytest

from arise_quant.market_data import (
    DataQualityError, EventSequenceGuard, EventType, MarketEvent, QualityPolicy, validate_event,
)

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def quote(**overrides):
    raw = {
        "event_type": "quote", "venue": "demo", "symbol": "btcusdt",
        "event_time": NOW.isoformat(), "received_time": NOW.isoformat(),
        "sequence": 5, "bid": "100", "ask": "101", "source": "fixture",
    }
    raw.update(overrides)
    return MarketEvent.from_mapping(raw)


def test_quote_normalizes_symbol_and_decimal():
    event = quote()
    assert event.symbol == "BTCUSDT"
    assert event.bid == Decimal("100")
    assert event.event_type is EventType.QUOTE


def test_quote_mid_price():
    result = validate_event(quote(), NOW)
    assert result.accepted and result.mid_price == Decimal("100.5")


@pytest.mark.parametrize("bid,ask", [("0", "1"), ("-1", "2"), ("2", "1"), ("NaN", "3")])
def test_invalid_quote_rejected(bid, ask):
    with pytest.raises(DataQualityError):
        quote(bid=bid, ask=ask)


def test_stale_event_rejected():
    event = quote(event_time=(NOW - timedelta(seconds=5)).isoformat())
    assert validate_event(event, NOW).reason == "STALE_EVENT"


def test_future_event_rejected():
    event = quote(event_time=(NOW + timedelta(seconds=2)).isoformat())
    assert validate_event(event, NOW).reason == "EVENT_FROM_FUTURE"


def test_missing_sequence_rejected_when_required():
    event = quote(sequence=None)
    assert validate_event(event, NOW, QualityPolicy(require_sequence=True)).reason == "SEQUENCE_REQUIRED"


def test_naive_timestamp_rejected():
    with pytest.raises(DataQualityError):
        quote(event_time="2026-12-19T12:00:00")


def test_sequence_guard_blocks_duplicate_and_regression():
    guard = EventSequenceGuard()
    first = quote(sequence=10)
    duplicate = quote(sequence=10)
    older = quote(sequence=9)
    assert guard.accept(first)
    assert not guard.accept(duplicate)
    assert not guard.accept(older)


def test_sequence_guard_separates_symbols():
    guard = EventSequenceGuard()
    assert guard.accept(quote(sequence=10))
    assert guard.accept(quote(symbol="ETHUSDT", sequence=1))


def test_trade_contract():
    event = MarketEvent.from_mapping({
        "event_type": "trade", "venue": "demo", "symbol": "ethusdt",
        "event_time": NOW.isoformat(), "received_time": NOW.isoformat(),
        "price": "25", "quantity": "0.4",
    })
    assert event.price == Decimal("25") and event.quantity == Decimal("0.4")


def test_candle_bounds():
    base = {
        "event_type": "candle", "venue": "demo", "symbol": "BTCUSDT",
        "event_time": NOW.isoformat(), "received_time": NOW.isoformat(),
        "open": 10, "high": 12, "low": 9, "close": 11, "volume": 100,
    }
    assert MarketEvent.from_mapping(base).event_type is EventType.CANDLE
    with pytest.raises(DataQualityError):
        MarketEvent.from_mapping({**base, "high": 10})
