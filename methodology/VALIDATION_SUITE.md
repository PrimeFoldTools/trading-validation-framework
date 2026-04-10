# Validation Suite

This document describes each statistical test in PrimeFold's validation pipeline. Every test operates on real trade-level profit and loss data produced by the backtest engine — not on aggregated metrics.

---

## 1. Monte Carlo Permutation Test

**Purpose:** Determine whether an observed profit factor is distinguishable from chance.

**Method:** Coin-flip v3 null hypothesis. For each of 10,000 simulations, trade outcomes are replaced with random sign-flipped returns (each trade has a 50/50 chance of being positive or negative, preserving the original magnitude distribution). The observed profit factor is compared against this null distribution.

**Why coin-flip, not trade shuffling:** Earlier implementations subsampled actual trades to construct the null, which produced a degenerate distribution (the null was too similar to the real signal). The coin-flip null creates a genuinely independent baseline that a real edge must beat.

**Pass criterion:** Observed PF ranks in the top 5% of the null distribution (p < 0.05).

**Sanity checks:**
- Random noise input correctly fails (p > 0.50 in testing)
- Strong synthetic edge correctly passes (p < 0.01 in testing)

---

## 2. Bootstrap Confidence Intervals

**Purpose:** Estimate the uncertainty around observed performance metrics.

**Method:** 10,000 resamples with replacement from the actual trade P&L sequence. For each resample, profit factor and Sharpe ratio are computed. The 2.5th and 97.5th percentiles define the 95% confidence interval.

**Pass criterion:** Lower bound of the 95% CI for profit factor exceeds 1.0.

**Interpretation:** If the lower bound is below 1.0, we cannot rule out that the observed profitability is a statistical artifact of the sample.

---

## 3. Walk-Forward Consistency

**Purpose:** Verify that edge quality is stable across time, not concentrated in a single favorable period.

**Method:** Data is divided into rolling windows. For each window, the strategy is evaluated on the out-of-sample segment. The consistency metric is the fraction of windows where the out-of-sample profit factor exceeds 1.0.

**Pass criterion:** Consistency >= 0.80 (at least 80% of windows are profitable out-of-sample).

**Why 0.80 and not 1.00:** Markets have regimes. A strategy that works in 100% of all windows is likely overfit to the specific window boundaries. 80% reflects genuine robustness while allowing for regime-specific underperformance.

---

## 4. Deflated Sharpe Ratio (DSR)

**Purpose:** Adjust for the multiple testing problem — when many strategies are tested, some will appear significant by chance.

**Method:** The DSR adjusts the observed Sharpe ratio downward based on the number of strategies tested, the skewness and kurtosis of returns, and the length of the track record.

**Configuration:** `n_strategies` is capped at the actual number of testable primitives (not the combinatorial space of parameter permutations). This prevents the adjustment from becoming so severe that no strategy can pass.

**Why cap at primitive count:** Each primitive represents a mechanistically distinct hypothesis about market structure. Parameter variations within a primitive are not independent hypotheses — they are perturbations of the same idea. Counting them separately would inflate the multiple testing penalty beyond what is scientifically justified.

---

## 5. Stress Tests

Three categories of stress test are applied:

### 5a. Parameter Perturbation

All tunable parameters are shifted by +/-20% from their defaults. If performance collapses under small parameter changes, the edge depends on a fragile calibration rather than a robust market phenomenon.

**Pass criterion:** Strategy remains profitable (PF > 1.0) at the majority of perturbed settings.

### 5b. Regime Exclusion

Each market regime (bull, bear, range, transition) is excluded in turn. If removing one regime destroys the edge, the strategy is regime-dependent and may fail when that regime ends.

**Output:** PF per regime, and PF with each regime excluded.

### 5c. Asset Universe Split

The asset universe is split 80/20. The strategy is developed on the 80% set and tested blind on the 20% held-out set. Walk-forward efficiency on the held-out set must exceed 0.80.

**Purpose:** Detects strategies that are overfit to specific assets rather than capturing a generalizable market phenomenon.

---

## 6. Adversarial Baselines

**Purpose:** Establish the signal-to-noise ratio by comparing real strategy performance against three null baselines.

### Random Entry
Uniform random entry signals are generated (preserving the approximate trade frequency of the real strategy). The backtest engine processes these random signals through identical execution logic, cost model, and exit rules.

### Shuffled Signal
The real strategy's entry signals are preserved in count but randomly redistributed across the time axis. This tests whether the timing of entries matters, or whether the edge comes purely from the exit/risk management rules.

### Inverted Signal
Every long entry becomes a short entry and vice versa. If the strategy has a real directional edge, inversion should produce poor results.

**Result:** Real edges outperform all three baselines by a factor of 6 to 22, depending on the strategy family. This ratio is the adversarial signal-to-noise metric.

---

## Promotion Criteria

An edge must satisfy ALL of the following to reach Tier A:

1. **Iron threshold:** PF >= 1.5 AND trades >= 10 at 0.20% slippage
2. **Quality filter:** Trades >= 20, 1.5 <= PF <= 10
3. **Tradeable:** Confirmed available on at least one live broker with sufficient daily volume
4. **Non-decayed:** Recent third performance >= 30% of first third performance
5. **Statistical:** Passes at least 3 of {Monte Carlo, walk-forward, stress test}

---

## Rejection Criteria

An edge is rejected (or demoted) if ANY of the following apply:

- PF < 1.0 at realistic transaction costs (the edge does not exist after friction)
- PF > 10 (likely artifact — division by near-zero gross loss)
- Fewer than 10 trades (insufficient sample for any statistical inference)
- Monte Carlo p-value > 0.50 (indistinguishable from random)
- Walk-forward consistency < 0.50 (majority of time windows are unprofitable)
- Performance collapses under +/-20% parameter shift (fragile calibration)
- Decay flag: recent performance is less than 30% of early performance
- Only profitable in a single market regime with fewer than 5 trades in other regimes

---

## Known Limitations

- **Low trade counts constrain statistical power.** Many iron edges have 10-30 trades, which makes Monte Carlo significance difficult to achieve. This is a data limitation inherent to daily-bar strategies on individual assets, not a methodological flaw.
- **Per-primitive testing, not held-out universe (for legacy set).** The original curvefit validation tests each strategy on its own iron edges, not on a held-out asset set. The held-out 80/20 split was added in Phase 3b for newer strategies.
- **Sharpe ratio approximation.** Annualization assumes bars_tested/252, which is imprecise for intraday timeframes. Sharpe is used as a secondary metric, not a promotion criterion.
