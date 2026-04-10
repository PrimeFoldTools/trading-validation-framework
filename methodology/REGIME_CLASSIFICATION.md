# Regime Classification

Market regime classification determines the macro environment in which each trade occurs. This is used both as a validation dimension (does the strategy work across regimes?) and as a standalone research output (what is the historical regime distribution?).

---

## Strict Classifier (Canonical)

The strict classifier is PrimeFold's canonical regime measurement. It uses two conditions that must be satisfied simultaneously over a sustained period:

### Conditions

1. **30-bar sustained directional bias:** The majority of the trailing 30 bars must show consistent directional movement (measured by close-to-close returns).

2. **EMA gap > 1%:** The spread between a fast and slow exponential moving average must exceed 1% of price. This filters out choppy, directionless periods where moving averages are intertwined.

### Regime Definitions

| Regime | Criteria |
|---|---|
| **BULL** | 30-bar sustained upward bias AND EMA gap > 1% (fast above slow) |
| **BEAR** | 30-bar sustained downward bias AND EMA gap > 1% (fast below slow) |
| **RANGE** | EMA gap < 1% AND low directional bias (neither bull nor bear conditions met, with low trailing volatility) |
| **TRANSITION** | Does not meet the sustained threshold for BULL, BEAR, or RANGE. Includes pullbacks within trends, early reversals, and periods of ambiguous direction. |

### Observed Distribution

| Regime | Percentage |
|---|---|
| BULL | 24% |
| BEAR | 26% |
| RANGE | 9% |
| TRANSITION | 42% |

### Key Findings

- **BULL and BEAR are nearly equal** (~25% each). This confirms the backtest engine is not biased toward bull markets. The "works in any regime" claim survives scrutiny.
- **TRANSITION is the largest bucket** (42%). This is expected — markets spend more time transitioning between states than sitting in stable trends or ranges.
- **RANGE is small** (9%). Strict range conditions (low volatility, flat EMAs) are genuinely rare. Most of what traders call "ranging" is actually transitional.

### Why the Strict Classifier

An earlier loose classifier (50/200 EMA crossover only) produced a 34/34/32 split across RANGE/BEAR/BULL. This was misleading — the RANGE bucket was inflated by including pullbacks, transitions, and early reversals that were not genuine range-bound conditions. The strict classifier corrects this by requiring both sustained bias and meaningful EMA separation.

The loose 34/34/32 numbers are retracted. Only the strict classifier numbers should be used in any analysis or public communication.

---

## Walk-Forward Hidden Markov Model (HMM)

For research purposes, PrimeFold also fits a Gaussian Hidden Markov Model to price data using a walk-forward methodology:

### Procedure

1. **Expanding window fit:** The HMM is trained on an expanding window of historical data, starting with a minimum of 252 bars (approximately one year of daily data).

2. **Periodic refit:** The model is refit every 63 bars (approximately one quarter) as more data becomes available.

3. **Out-of-sample prediction only:** Regime labels are assigned only to bars that were not in the training window at the time of the most recent fit. This prevents look-ahead bias in regime classification.

### Purpose

The walk-forward HMM provides a probabilistic regime estimate that can be used for regime-conditional strategy analysis. Unlike the strict classifier (which is deterministic and rule-based), the HMM captures gradual regime transitions and assigns probability weights rather than hard labels.

### Limitation

HMM state labels are not inherently meaningful (they are numbered, not named). Post-hoc mapping to BULL/BEAR/RANGE requires interpretation of state means and variances. This mapping is stable in practice but is a modeling assumption, not an observation.

---

## How Regime Classification Is Used in Validation

### Regime Exclusion Stress Test

Each regime is excluded in turn, and the strategy's performance is recomputed on the remaining data. This answers: "If this regime disappears from the market, does the strategy still work?"

A strategy that is only profitable during BULL regimes will fail this test when BULL is excluded.

### Per-Regime Performance Reporting

Every validated edge includes per-regime profit factor breakdowns. This allows users to understand where an edge lives and where it is weak, rather than relying on a single aggregate number.

### Regime Balance as a System Property

The near-equal BULL/BEAR distribution (24% vs 26%) is a property of the dataset, not a claim about future regime frequency. It means that the backtest sample includes roughly equal exposure to both directional environments, which strengthens the validity of aggregate performance metrics.
