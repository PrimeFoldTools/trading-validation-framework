# PrimeFold Data Layer v1.0 — LOCKED

**Lock date:** 2026-04-10
**Lock authority:** Collin Nerdahl
**Status:** LOCKED

> **v1.0 snapshot — April 2026.** The numbers below describe PrimeFold's v1.0 data layer at lock time: a point-in-time snapshot, not current totals. A v1.1 rebuild is underway. For current scope, see [primefold.tools](https://primefold.tools).

---

## What This Document Is

This is the canonical reference for the v1.0 PrimeFold trading edge dataset. Every product, indicator, and marketing claim draws from the dataset described here. No edge or claim leaves the building unless it is traceable back to this document.

If you are an external party reviewing PrimeFold for partnership, acquisition, audit, or licensing — start here.

---

## Headline Numbers

> **PrimeFold tested 50 strategies across 3,000+ assets on 7 timeframes with real transaction costs — over 5.1 million backtests with realistic per-asset transaction costs and adversarial baselines. 46 strategies are production-ready. 42 are LOCKED in v1.0. 4 are flagged experimental and excluded from public products until they earn their way in.**

| Metric | v1.0 |
|---|---|
| Strategies tested | 50 |
| Strategies production-ready | 46 |
| **Strategies LOCKED in v1.0** | **42** |
| Strategies experimental | 4 |
| Assets tested | 3,025 |
| Timeframes | 7 |
| Total backtests | ~5.1M |
| Raw iron edges | 31,611 |
| Quality iron (n>=20, 1.5<=PF<=10) | 9,967 |
| Tradeable iron | 5,506 |
| Tradeable + slippage survivors | 5,009 |
| Active (non-decayed) | 4,390 |
| **Tier A singles** | **1,275** |
| **Tier A combos** (lookback=3) | **64** |
| **Total Tier A** | **1,339** |
| Grade A (score at practical ceiling) | 7 |
| Deployable specs | ~120 |
| Adversarial signal-to-noise ratio | 6-22x |

---

## The 42 LOCKED Strategies

### Original 38

| Family | Count | Brand Names |
|---|---|---|
| MeanReversion | 4 | Tide Turn, Ridge Range, Riptide, Drift Dial |
| TrendContinuation | 6 | Trend Terrain, Momentum Map, Pull Pocket, Trail Marker, Trend Tracer, Ribbon Run |
| Breakout | 5 | Launch Box, Range Runner, Range Rail, Pressure Point, Break Burst |
| LiquidityVolume | 3 | Flash Point, Depth Gauge, Price Path |
| PrecisionEntry | 5 | Strike Zone, Value Void, Surge Signal, Reaction Range, Retrace Region |
| RegimeContext | 5 | Weather Window, Sky State, Cloud Cover, Trap Door, Force Factor |
| Forecasting | 6 | Slipstream, Tailwind, Undercurrent, Fault Line, Stress Split, Rhythm Meter |
| Other | 4 | Timing Grid, Funding Flow (crypto only), PrimeFold Command (unified), Seasonality (deprecated) |

### 8 Newly Locked (Phase 3b validated)

| Brand Name | Family | Sensitivity | Holdout WFE |
|---|---|---|---|
| Tide Volume | LiquidityVolume | 92% | 0.91 |
| Horizon Line | Breakout | 85% | 0.90 |
| Long Wave | TrendContinuation | 82% | 0.92 |
| Night Shift | PrecisionEntry | 94% | n/a |
| Storm Band | Breakout | 70% | 0.87 |
| North Star | MeanReversion | 70% | 0.81 |
| Climate Control | RegimeContext | 68% | 1.29 |
| Money Tide | LiquidityVolume | 52% | 0.99 |

---

## The 4 Experimental Strategies

These strategies are excluded from customer-facing products until they earn LOCK status.

| Brand Name | Reason |
|---|---|
| Rhythm Section | Borderline sensitivity (61%), insufficient iron for holdout split |
| Harvest Window | Fragile sensitivity (42%), needs parameter retune |
| Pace Car | Fragile sensitivity (40%), needs parameter retune |
| Opening Bell | Untestable on daily bars (1 iron edge), needs intraday data |

---

## Methodology Summary

### Backtest Engine

- Next-bar entry (no same-bar look-ahead)
- Slippage baked into entry/exit prices
- Commission + spread/2 as execution cost (slippage not double-counted)
- ATR stops/targets with Wilder's RMA
- 200-bar warmup skip
- Default exits: ATR stop=2.0, target=6.0 (asymmetric)

### Cost Model

- Stocks: 0.04% round-trip
- Crypto: 0.29-0.65% round-trip
- Iron threshold: PF >= 1.5 AND trades >= 10 at 0.20% slippage
- Quality threshold: trades >= 20, 1.5 <= PF <= 10

### Statistical Validation

- Monte Carlo permutation: vectorized sign-flip null (coin-flip v3), 10,000 simulations
- Bootstrap: 10,000 resamples on actual trade P&L
- Walk-forward: rolling windows, consistency threshold = 0.80
- Deflated Sharpe Ratio: n_strategies capped at actual primitive count
- Stress tests: parameter perturbation (+/-20%), regime exclusion, asset universe split
- Unit tests: 21/21 passing including sanity checks (random noise fails, synthetic edge passes)

### Adversarial Baselines

- Random entry: real edges beat at 6-22x
- Shuffled signal: real edges beat at 6-22x
- Inverted signal: real edges beat at 6-22x

### Curvefit Validation

- 27 of 35 testable strategies pass 3/3 (OOS split + double friction + WFE)
- Phase 3b: 9 of 12 newly tested pass 80/20 held-out asset universe (WFE >= 0.81)

### Regime Classification

- Strict classifier: 30-bar sustained bias + EMA gap > 1%
- Distribution: 24% BULL / 26% BEAR / 9% RANGE / 42% TRANSITION
- BULL approximately equals BEAR — engine is not bull-biased

---

## Schema v1.0

### Required Fields (present on all edges)

| Field | Description |
|---|---|
| `symbol` | Asset ticker |
| `timeframe` | Bar interval |
| `strategy` | Strategy identifier |
| `slippage_pct` | Slippage tier (0.20 for iron) |
| `profit_factor` | Gross profit / gross loss |
| `win_rate_pct` | Winning trades / total |
| `total_trades` | Trade count |
| `total_return_pct` | Equity curve final return |
| `max_drawdown_pct` | Peak-to-trough maximum drawdown |
| `sharpe_ratio` | Annualized Sharpe (approximate for intraday) |

### v1.0 Enrichments (coverage varies)

| Field | Coverage | Notes |
|---|---|---|
| `expectancy_r` | 6.8% | R-unit expectancy, present on recent sweep additions only |
| `survivorship` | 6.8% | Active/suspect/unknown classification |
| `validated_at` | 100% | ISO timestamp of edge creation |

Legacy edges retain their schema without fabricated backfill. Missing fields will be populated via targeted re-runs in v1.1.

---

## What v1.0 Does NOT Include

- Per-asset-class slippage model inline in the iron filter (uses flat 0.20% threshold)
- Multi-asset strategies (pair rotation, sector rotation, cross-asset filters)
- Options-aware strategies (implied vol surface, skew, term structure)
- The 4 experimental strategies in public products

---

## Disclaimer

PrimeFold's edge data is generated by historical backtests with realistic per-asset-class transaction costs, walk-forward validation, Monte Carlo permutation, deflated Sharpe ratio, stress testing, and adversarial baselines (random / shuffled / inverted). All claims herein are derived from the v1.0 LOCKED dataset. **Past performance is not indicative of future results.** Edges decay; the v1.0 dataset captures a point-in-time snapshot. PrimeFold does not provide investment advice. Trading involves substantial risk of loss. Use only risk capital. Verify any edge against your own broker, instrument availability, and live conditions before deploying capital.

---

## Update Policy

Changes that do NOT break the v1.0 lock:

- Adding new asset sweeps or new strategies (produces v1.1, v1.2, etc.)
- Promoting experimental strategies to locked
- Schema enrichment backfill on legacy edges via re-runs

Changes that BREAK the lock and require v2.0:

- Engine behavior changes (entry timing, cost model, exit logic)
- Methodology changes (new test types, threshold changes)
- Removing previously-locked strategies without explicit deprecation
- Redefining "iron" or "Tier A" criteria
