# Safety and Trading Boundaries

## Default posture
- Research-only; no live order submission in the initial scaffold.
- Live execution stays disabled until a separately reviewed, broker-specific implementation exists.
- Missing, stale, conflicting, or malformed data must reject an action.
- Risk limits are enforced outside strategy logic and cannot be overridden by AI or confidence scores.

## Required before live deployment
- Server-side secret storage and least-privilege credentials; never commit API keys.
- Broker/exchange order and position reconciliation, including partial fills and unknown outcomes.
- Idempotent client order IDs and duplicate-submit protection.
- Daily loss, drawdown, exposure, concentration, leverage, margin and position limits.
- Independent emergency stop, cancel-all policy, and recovery procedure.
- Rate limits, retry budgets, timeouts, circuit breakers, and explicit uncertain-submission handling.
- Monitoring, immutable audit events, alerting, and operational ownership.
- Contract specifications, realistic fees, spread, slippage, funding/swap, latency and market impact.
- Walk-forward, out-of-sample, stress, and failure-mode tests; no backtest-only launch decision.

Trading can lose all allocated capital and leveraged products can lose money rapidly. A simulator or passing test suite does not prove profitability or live safety.
