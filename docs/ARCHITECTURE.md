# ARISE QUANT — Architecture (Draft)

## Core separation
1. Adapters ingest venue data and normalize timestamps, symbols, prices, sizes, sequence IDs, and source metadata.
2. Data quality checks age, gaps, ordering, schema, and source integrity. Invalid data blocks downstream action.
3. Research performs feature generation, replay, strategy evaluation, and backtesting. Research modules cannot submit orders.
4. Strategy interface emits an intent with rationale and evidence references; it does not decide whether an order is allowed.
5. Risk gate is deterministic, independently configured, and fail-closed. Strategy output cannot override limits.
6. Order manager owns idempotent client IDs, state transitions, retries, partial fills, and cancellation tracking.
7. Reconciliation compares local state with venue state after startup, reconnects, timeouts, and order events.
8. Venue execution adapter is future work and isolated from research/UI processes.

## Instrument considerations
Crypto spot and futures differ in fees, funding, contract sizes, tick/step sizes, and liquidation rules. FX and XAUUSD require broker-specific symbol specs, session calendars, pricing, margin, and execution APIs. Generic candles are not executable broker quotes.

This is a target design, not a claim that components already exist.
