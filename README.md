# PrimeFold Trading Validation Framework

A rigorous, multi-layered validation methodology for systematic trading strategies. This repository documents the statistical and adversarial testing framework used to separate real trading edges from curve-fit noise.

**This is a methodology repository.** It contains no proprietary strategy code, no edge data, and no signal implementations. Its purpose is to make PrimeFold's validation process transparent and auditable.

> **v1.0 snapshot — April 2026.** The figures in this repository describe PrimeFold's v1.0 data layer at lock time: a point-in-time methodology snapshot, not current totals. A v1.1 rebuild is underway. For current scope, see [primefold.tools](https://primefold.tools).

---

## Scale

| Dimension | Value |
|---|---|
| Strategies tested | 50 |
| Assets tested | 3,025 (equities, ETFs, crypto, commodities, treasuries) |
| Timeframes | 7 |
| Total backtests executed | ~5.1 million |
| Transaction cost model | Per-asset-class realistic friction |
| Entry model | Next-bar open (no same-bar look-ahead) |

---

## Tier Hierarchy

Edges are promoted through progressively stricter filters. Each tier is a strict subset of the one above it.

| Tier | Description |
|---|---|
| **Raw iron** | Survives realistic friction at 0.20% slippage. Profit factor >= 1.5, trades >= 10. |
| **Quality iron** | + trades >= 20, 1.5 <= PF <= 10 (caps outlier artifacts) |
| **Tradeable iron** | + confirmed tradeable on live brokers + average daily volume thresholds |
| **Slippage survivors** | + survives per-asset-class slippage model |
| **Active (non-decayed)** | + recent performance >= 30% of early performance (decay filter) |
| **Tier A** | + passes 3 or more formal statistical tests (Monte Carlo, walk-forward, stress) |
| **Grade A** | Top 0.1% by composite scoring (score at practical ceiling) |
| **Deployable specs** | Tier A + R-multiple >= 2.5 + max consecutive losses <= 5 + 6-50 trades/year |

At each stage, the majority of candidates are rejected. The framework is designed to be conservative: false negatives (rejecting real edges) are tolerable; false positives (promoting noise) are not.

---

## Statistical Validation Suite

Each test is described in detail in [`methodology/VALIDATION_SUITE.md`](methodology/VALIDATION_SUITE.md).

### Core Tests

| Test | Method | Configuration |
|---|---|---|
| **Monte Carlo permutation** | Vectorized sign-flip null (coin-flip v3) | 10,000 simulations |
| **Bootstrap** | Resample actual trade P&L with replacement | 10,000 resamples |
| **Walk-forward consistency** | Rolling window train/test | Consistency threshold: 0.80 |
| **Deflated Sharpe Ratio** | Adjusts for multiple testing | n_strategies capped at actual primitive count |
| **Stress tests** | Parameter perturbation, regime exclusion, asset split | +/-20% on all parameters |

### Adversarial Baselines

Real edges are compared against three null distributions:

- **Random entry:** Uniform random signal generation
- **Shuffled signal:** Preserve signal count, randomize timing
- **Inverted signal:** Flip every long to short and vice versa

**Result: 6-22x signal-to-noise ratio.** Real edges outperform all three baselines by a factor of 6 to 22, depending on the strategy family.

### Curvefit Validation

- 80/20 out-of-sample split
- Double friction stress test (2x transaction costs)
- Walk-forward efficiency measurement
- **Result:** 27 of 35 testable strategies pass all three criteria.

### Held-Out Asset Universe

Strategies are validated on a held-out 20% of the asset universe that was never used during development. Walk-forward efficiency on the held-out set must exceed 0.80.

---

## Strategy Families

PrimeFold organizes strategies into 7 mechanistic families. See [`methodology/FAMILY_TAXONOMY.md`](methodology/FAMILY_TAXONOMY.md) for details.

| Family | What It Captures |
|---|---|
| MeanReversion | Overextension and snap-back dynamics |
| TrendContinuation | Sustained directional momentum |
| Breakout | Range compression followed by expansion |
| LiquidityVolume | Volume anomalies, institutional footprints |
| PrecisionEntry | Price structure (gaps, supply/demand, retracement) |
| RegimeContext | Macro environment, trend strength, volatility regime |
| Forecasting | Divergence, cycles, embedded state models |

**Herfindahl concentration index: 0.1491** — effectively equal distribution across all 7 families. No single family dominates the validated edge set.

---

## Regime Classification

Market regime is measured using a strict classifier. See [`methodology/REGIME_CLASSIFICATION.md`](methodology/REGIME_CLASSIFICATION.md).

| Regime | Allocation |
|---|---|
| BULL | 24% |
| BEAR | 26% |
| RANGE | 9% |
| TRANSITION | 42% |

BULL and BEAR are nearly equal (~25% each), confirming the engine is not biased toward bull markets.

---

## Cost Model

Transaction costs are modeled per asset class with realistic defaults. See [`methodology/COST_MODEL.md`](methodology/COST_MODEL.md).

- Stocks: 0.04% round-trip
- Crypto: 0.29-0.65% round-trip (exchange-dependent)
- Next-bar entry with slippage baked into execution price
- ATR-based stops and targets using Wilder's RMA
- 200-bar warmup period excluded from statistics

---

## Documentation

| File | Contents |
|---|---|
| [`methodology/VALIDATION_SUITE.md`](methodology/VALIDATION_SUITE.md) | Detailed description of each statistical test |
| [`methodology/COST_MODEL.md`](methodology/COST_MODEL.md) | Transaction cost modeling methodology |
| [`methodology/REGIME_CLASSIFICATION.md`](methodology/REGIME_CLASSIFICATION.md) | Regime measurement and classification |
| [`methodology/FAMILY_TAXONOMY.md`](methodology/FAMILY_TAXONOMY.md) | Strategy family definitions and balance metrics |
| [`LOCKED.md`](LOCKED.md) | v1.0 data layer specification (sanitized) |

---

## Links

- **Website:** [primefold.tools](https://primefold.tools)
- **Organization:** [github.com/PrimeFoldTools](https://github.com/PrimeFoldTools)

---

## Disclaimer

PrimeFold's edge data is generated by historical backtests with realistic per-asset-class transaction costs, walk-forward validation, Monte Carlo permutation, deflated Sharpe ratio, stress testing, and adversarial baselines (random, shuffled, inverted). **Past performance is not indicative of future results.** Edges decay; all datasets capture a point-in-time snapshot. PrimeFold does not provide investment advice. Trading involves substantial risk of loss. Use only risk capital. Verify any edge against your own broker, instrument availability, and live conditions before deploying capital.

---

## License

MIT. See [LICENSE](LICENSE).

---

*Built by [PrimeFold Trading](https://primefold.tools)*
