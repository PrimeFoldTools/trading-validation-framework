# Trading Validation Framework

**Professional-grade validation for trading strategies. Don't trust your backtest until it survives these tests.**

Most retail traders backtest a strategy, see a good profit factor, and start trading. That's how you lose money. A backtest only proves your strategy worked on data it was designed on. This framework proves it works on data it's *never seen*.

Built by [PrimeFold Trading](https://primefold.tools) — the methodology behind 2.3M+ backtests across 3,000 assets.

---

## The Problem

A strategy with PF 2.5 on your backtest might have PF 0.8 on data it hasn't seen. That's curve-fitting — and it's the #1 killer of retail trading accounts.

**Signs your strategy is curve-fit:**
- It only works on one asset or timeframe
- Changing a parameter by 10% kills it
- It hasn't been tested on data from a different time period
- You optimized it and tested it on the same data
- It doesn't survive realistic transaction costs

## The Solution: 7-Layer Validation

This framework implements 7 independent tests. A strategy must pass ALL of them before you risk real money.

### Layer 1: Out-of-Sample Split (70/30)
Train on the first 70% of data. Test on the last 30% — once, at the very end, no peeking. If OOS profit factor drops below 1.0, your strategy is curve-fit.

**Pass criteria:** OOS PF > 1.0 AND OOS/IS ratio > 50%

### Layer 2: Walk-Forward Efficiency
Split data into 5 rolling windows. Train on each, test on the next. Measures consistency across different time periods.

**Pass criteria:** WFE ratio > 50% (OOS profit is at least half of IS profit)

### Layer 3: Monte Carlo Permutation
Shuffle your trade sequence 10,000 times. If your actual PF is in the top 5% of random orderings, the edge is real — not luck.

**Pass criteria:** p-value < 0.05 (95th percentile or better)

### Layer 4: Bootstrap Confidence Intervals
Resample trades with replacement 5,000 times. Get the 95% confidence interval on your PF. If the lower bound is below 1.0, you can't be confident the edge exists.

**Pass criteria:** 95% CI lower bound > 1.0

### Layer 5: Double Friction Stress Test
Double your expected commissions and add slippage. Is the strategy still profitable? If a small increase in costs kills your edge, the edge is too thin to trade.

**Pass criteria:** PF > 1.0 at 2x normal friction

### Layer 6: Regime Segmentation
Split your trades by market regime (bull, bear, crisis, normal). Does the strategy work in all conditions, or only one? A strategy that only works in bull markets will destroy you in a bear market.

**Output:** PF per regime. Know where your edge lives and where it dies.

### Layer 7: Parameter Stability (Plateau Test)
Shift your main parameters by ±10-20%. Does performance remain stable? If you're standing on a "spike" (one magic number works, neighbors don't), you're overfit. You want a "plateau" (many nearby settings work).

**Pass criteria:** Adjacent parameter values remain profitable

---

## Quick Start

```python
from validation import validate_strategy

results = validate_strategy(
    signal_fn=your_signal_function,
    data=your_ohlcv_data,
    symbol="SPY",
    timeframe="1d",
    commission_pct=0.1,
)

print(results['grade'])       # A, B, C, D, or F
print(results['oos_pf'])      # Out-of-sample profit factor
print(results['survives_friction'])  # True/False
print(results['regime_pf'])   # PF per market regime
```

---

## Installation

```bash
pip install trading-validation-framework
# or
git clone https://github.com/PrimeFoldTools/trading-validation-framework
cd trading-validation-framework
pip install -e .
```

## Requirements

- Python 3.9+
- pandas, numpy
- No proprietary data required — works with any OHLCV DataFrame

---

## What This Framework Does NOT Do

- **Does not generate signals.** Bring your own strategy.
- **Does not guarantee profits.** It tells you if your strategy is probably curve-fit.
- **Does not replace forward testing.** Validation is necessary but not sufficient. Paper trade for 1-3 months after passing all 7 layers.
- **Does not include our proprietary primitives or data.** This is the methodology, not the edge.

---

## The Validation Checklist

Before risking real money, your strategy should:

- [ ] Pass 70/30 OOS split (PF > 1.0)
- [ ] Walk-forward efficiency > 50%
- [ ] Monte Carlo p-value < 0.05
- [ ] Bootstrap CI lower bound > 1.0
- [ ] Survive double friction
- [ ] Have positive PF in at least 2 of 4 regimes
- [ ] Parameters on a plateau, not a spike
- [ ] Forward tested for 30+ trades (paper or small size)

**If your strategy can't pass this checklist, don't trade it.** Find out in a backtest, not with your savings.

---

## Methodology Details

### Regime Classification
We classify each bar into one of four regimes based on the SPY benchmark:
- **BULL:** 20-day return > 2%
- **BEAR:** 20-day return < -2%
- **CRISIS:** 20-day volatility in top 10th percentile
- **NORMAL:** Everything else

Your strategy's trades are then categorized by which regime they entered in, and PF is computed per regime.

### Composite Grading
Each test contributes to a composite score (0-100):
- Monte Carlo significance: 0-25 points
- Bootstrap stability: 0-20 points
- Walk-forward consistency: 0-20 points
- Drawdown manageability: 0-15 points
- Stress survival: 0-20 points

Grades:
- **A (85+):** Institutional-grade. Trade with confidence.
- **B (70-84):** Strong. Trade with standard sizing.
- **C (55-69):** Moderate. Trade small, monitor closely.
- **D (40-54):** Weak. Do not trade live.
- **F (<40):** Failed. Strategy is likely curve-fit.

---

## Additional Tests (Advanced)

### Ablation Testing
If your strategy uses multiple filters, test each filter's marginal contribution by removing one at a time. If removing a filter doesn't change performance, that filter is doing nothing. If removing a filter destroys performance, your edge depends on one fragile rule.

### Turnover Analysis
Count trades per year. High-frequency strategies (50+ trades/year) are more sensitive to transaction costs. Low-frequency strategies (3-5 trades/year) need longer validation periods.

### Liquidity Filtering
Not every edge is tradeable. Check that the asset has sufficient daily volume to execute your position size without moving the market. Our framework classifies assets into HIGH (>$10M/day), MEDIUM (>$1M/day), LOW (>$100K/day), and MICRO (<$100K/day) tiers with appropriate slippage adjustments.

### Portfolio Correlation
If you're running multiple strategies, check that their returns are uncorrelated. Five strategies that all lose money on the same days is one strategy, not five.

---

## Background

This framework was developed during the construction of PrimeFold Trading's research infrastructure. We tested 27 signal primitives across 3,000 assets and 10 timeframes. Only 7 of 27 primitives passed out-of-sample validation. Only 1 survived double friction as a standalone signal.

The gap between "looks good in backtest" and "actually works" is enormous. This framework exists to measure that gap honestly.

---

## Contributing

PRs welcome. If you have a validation test we're missing, open an issue.

## License

MIT — use it, share it, improve it. The more people validate their strategies properly, the fewer blow up their accounts.

---

*Built by [PrimeFold Trading](https://primefold.tools) — Tools that think. Systems that scale. Decisions that compound.*
