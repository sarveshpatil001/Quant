# ARISE QUANT

Research-first, multi-market quantitative trading infrastructure for crypto, FX, and broker-specific instruments such as XAUUSD.

> **Status: early scaffold.** This repository is not a profitable strategy, broker-connected platform, or live trading bot. No live order execution is implemented or authorized.

## Principles
- Evidence before signal; model confidence is not market evidence.
- Deterministic risk controls can veto any strategy.
- Research, replay, paper/demo, and live execution are separate trust levels.
- Explicit timestamps, data quality, transaction costs, and audit trails.
- Fail closed on stale, missing, malformed, or unreconciled state.
- No credentials in source code, client bundles, logs, or Git.

## Planned architecture
Market data adapters → normalized events → research/replay → strategy evaluation → deterministic risk gate → order lifecycle/reconciliation → broker adapter (future, gated).

## Repository status
Initial foundation and documentation are being added. Planned modules include market data validation, research/backtesting, deterministic risk, order lifecycle, reconciliation, and broker adapters.

## Scope and limitations
This is a software engineering and research project, not investment advice. Backtests and simulations can mislead and do not establish future performance. A fast loop or many order requests per minute does not imply exchange fills or profitable edge. XAUUSD requires broker-specific feed, contract and execution details; generic market quotes are not executable broker prices.

Before live trading, the system needs broker-specific integration, independent risk enforcement, secure secret handling, persistent authoritative state, reconciliation, kill switches, operational monitoring, and extensive validation. Live execution remains disabled until reviewed.
