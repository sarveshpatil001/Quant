"""Normalized market-data contracts and fail-closed validation.

Research scaffold only: this module does not connect to a venue or place orders.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Any


class EventType(str, Enum):
    QUOTE = "quote"
    TRADE = "trade"
    CANDLE = "candle"


class DataQualityError(ValueError):
    """Raised when a market event is invalid or unsafe for downstream use."""


def parse_timestamp(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise DataQualityError("timestamp must be ISO-8601") from exc
    else:
        raise DataQualityError("timestamp must be ISO-8601 string or datetime")
    if dt.tzinfo is None:
        raise DataQualityError("timestamp must include timezone")
    return dt.astimezone(timezone.utc)


def positive_decimal(value: Any, field: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise DataQualityError(f"{field} must be numeric") from exc
    if not result.is_finite() or result <= 0:
        raise DataQualityError(f"{field} must be finite and positive")
    return result


@dataclass(frozen=True, slots=True)
class MarketEvent:
    event_type: EventType
    venue: str
    symbol: str
    event_time: datetime
    received_time: datetime
    sequence: int | None = None
    bid: Decimal | None = None
    ask: Decimal | None = None
    price: Decimal | None = None
    quantity: Decimal | None = None
    source: str = "unknown"

    @classmethod
    def from_mapping(cls, raw: dict[str, Any]) -> "MarketEvent":
        try:
            kind = EventType(raw["event_type"])
            venue = str(raw["venue"]).strip()
            symbol = str(raw["symbol"]).strip()
            source = str(raw.get("source", "unknown")).strip()
            event_time = parse_timestamp(raw["event_time"])
            received_time = parse_timestamp(raw["received_time"])
        except (KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, DataQualityError):
                raise
            raise DataQualityError("missing or invalid required event fields") from exc

        if not venue or not symbol or not source:
            raise DataQualityError("venue, symbol, and source cannot be blank")
        sequence = raw.get("sequence")
        if sequence is not None and (isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0):
            raise DataQualityError("sequence must be a non-negative integer")

        bid = ask = price = quantity = None
        if kind is EventType.QUOTE:
            bid = positive_decimal(raw.get("bid"), "bid")
            ask = positive_decimal(raw.get("ask"), "ask")
            if ask < bid:
                raise DataQualityError("ask must be greater than or equal to bid")
        elif kind is EventType.TRADE:
            price = positive_decimal(raw.get("price"), "price")
            quantity = positive_decimal(raw.get("quantity"), "quantity")
        elif kind is EventType.CANDLE:
            price = positive_decimal(raw.get("close"), "close")
            quantity = positive_decimal(raw.get("volume"), "volume")
            for field in ("open", "high", "low"):
                positive_decimal(raw.get(field), field)
            o, h, l, c = (Decimal(str(raw[x])) for x in ("open", "high", "low", "close"))
            if h < max(o, c, l) or l > min(o, c, h):
                raise DataQualityError("invalid candle OHLC bounds")
        return cls(kind, venue, symbol.upper(), event_time, received_time, sequence, bid, ask, price, quantity, source)


@dataclass(frozen=True, slots=True)
class QualityPolicy:
    max_age_ms: int = 1500
    max_future_skew_ms: int = 250
    require_sequence: bool = False


@dataclass(frozen=True, slots=True)
class QualityResult:
    accepted: bool
    reason: str
    age_ms: float
    mid_price: Decimal | None = None


def validate_event(event: MarketEvent, now: datetime, policy: QualityPolicy = QualityPolicy()) -> QualityResult:
    now_utc = parse_timestamp(now)
    age_ms = (now_utc - event.event_time).total_seconds() * 1000
    if policy.max_age_ms < 0 or policy.max_future_skew_ms < 0:
        raise ValueError("quality policy thresholds cannot be negative")
    if age_ms < -policy.max_future_skew_ms:
        return QualityResult(False, "EVENT_FROM_FUTURE", age_ms)
    if age_ms > policy.max_age_ms:
        return QualityResult(False, "STALE_EVENT", age_ms)
    if event.received_time > now_utc:
        return QualityResult(False, "RECEIVE_TIME_FROM_FUTURE", age_ms)
    if policy.require_sequence and event.sequence is None:
        return QualityResult(False, "SEQUENCE_REQUIRED", age_ms)
    mid = (event.bid + event.ask) / Decimal(2) if event.event_type is EventType.QUOTE else None
    return QualityResult(True, "ACCEPTED", age_ms, mid)


class EventSequenceGuard:
    """Tracks last sequence/time per venue-symbol; rejects duplicates and regressions."""

    def __init__(self) -> None:
        self._last: dict[tuple[str, str], tuple[int | None, datetime]] = {}

    def accept(self, event: MarketEvent) -> bool:
        key = (event.venue, event.symbol)
        previous = self._last.get(key)
        if previous:
            last_sequence, last_time = previous
            if event.event_time < last_time:
                return False
            if event.sequence is not None and last_sequence is not None and event.sequence <= last_sequence:
                return False
        self._last[key] = (event.sequence, event.event_time)
        return True
