# Roadmap

## Stage 0 — Foundation
- [x] Repository and project overview
- [x] Safety boundary and architecture draft
- [ ] Python package scaffold and CI

## Stage 1 — Data contracts
- [ ] Normalized quote/trade/candle schemas with source, event and receive timestamps
- [ ] Staleness, sequence, gap, malformed payload, and symbol metadata checks
- [ ] Deterministic market-data fixtures and tests

## Stage 2 — Research engine
- [ ] Indicators and feature library with unit tests
- [ ] Cost-aware backtesting with no lookahead
- [ ] Train/holdout split, walk-forward evaluation, report exports
- [ ] Sensitivity and robustness checks; disclose multiple-testing risk

## Stage 3 — Risk and lifecycle
- [ ] Portfolio exposure and stop-risk admission gate
- [ ] Append-only order event ledger and idempotency
- [ ] Partial fill/cancel/timeout/unknown state handling
- [ ] Snapshot reconciliation and fail-closed recovery

## Stage 4 — Shadow/demo
- [ ] Read-only market feed and shadow signals
- [ ] Demo account adapter, monitoring, and kill switch
- [ ] Long-running fault injection and operational rehearsal

## Stage 5 — Broker-specific review
- [ ] Separate crypto and FX/XAUUSD adapters
- [ ] Security, API permission, and risk review
- [ ] Live remains off until controlled release criteria pass
