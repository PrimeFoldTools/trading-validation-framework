# Strategy Family Taxonomy

PrimeFold organizes its 50 tested strategies into 7 mechanistic families. Each family represents a distinct hypothesis about what drives profitable trading opportunities. Strategies within a family share a core mechanism but differ in implementation details, timeframe sensitivity, and asset affinity.

---

## The 7 Families

### 1. MeanReversion

**Mechanism:** Identifies overextended price moves and trades the snap-back toward equilibrium.

**Core assumption:** Prices that deviate significantly from a mean (moving average, statistical band, or structural level) tend to revert. The further the deviation, the stronger the reversion pull.

**Typical indicators:** Stochastic oscillators, Bollinger Band extremes, RSI divergence, adaptive mean calculations.

**Regime affinity:** Strongest in RANGE and TRANSITION regimes. Can underperform in strong trends where "overextended" prices continue extending.

**Exit behavior:** Stable with default ATR exits. The only family where default stop/target parameters require no family-specific adjustment.

---

### 2. TrendContinuation

**Mechanism:** Identifies established trends and enters in the direction of the trend, expecting continuation.

**Core assumption:** Trends persist longer than random walk theory predicts. Once a trend is established (confirmed by multiple indicators), the probability of continuation exceeds the probability of reversal.

**Typical indicators:** Moving average ribbons, momentum oscillators, Supertrend, Parabolic SAR, trend slope measurements.

**Regime affinity:** Strongest in BULL and BEAR regimes. Weakest in RANGE.

**Exit behavior:** Benefits from wider profit targets (8.0x ATR vs default 6.0x). Trends that are real tend to run further than mean-reversion setups.

---

### 3. Breakout

**Mechanism:** Detects consolidation (range compression) and trades the subsequent expansion.

**Core assumption:** Periods of low volatility and tight ranges precede high-volatility directional moves. The breakout from consolidation carries momentum.

**Typical indicators:** Donchian channels, Turtle breakout rules, consolidation pattern detection, 52-week high/low proximity, Keltner channels.

**Regime affinity:** Regime-agnostic in theory, but strongest at TRANSITION-to-TREND inflection points.

**Exit behavior:** Benefits from wider profit targets (8.0x ATR). Breakouts that are real tend to produce large moves.

---

### 4. LiquidityVolume

**Mechanism:** Uses volume anomalies and order flow proxies to detect institutional activity.

**Core assumption:** Unusual volume (relative to recent history) signals informed participation. Price moves accompanied by volume confirmation are more likely to persist than low-volume moves.

**Typical indicators:** On-balance volume, VWAP deviation, volume profile analysis, Chaikin Money Flow, liquidity flash detection.

**Regime affinity:** Works across all regimes but is most valuable as a confirmation layer rather than a standalone signal.

**Exit behavior:** Benefits from wider profit targets (8.0x ATR). Volume-confirmed moves tend to have larger magnitude.

---

### 5. PrecisionEntry

**Mechanism:** Identifies specific price structure anomalies (gaps, supply/demand zones, retracement levels) for high-precision entries.

**Core assumption:** Certain price structures create predictable short-term reactions. Fair value gaps get filled, supply/demand zones produce rejections, Fibonacci levels attract price.

**Typical indicators:** Gap detection, supply/demand zone mapping, Fibonacci retracement, fair value gap analysis, overnight fade patterns.

**Regime affinity:** Relatively regime-agnostic. Works on price structure rather than directional bias.

**Exit behavior:** Uniquely benefits from trailing stops. 44% of PrecisionEntry edges show improved out-of-sample performance with trailing stop exits versus fixed target exits.

---

### 6. RegimeContext

**Mechanism:** Trades based on the macro environment — volatility regime, trend strength, intermarket relationships.

**Core assumption:** The market environment itself is a tradeable signal. Regime transitions (e.g., low-vol to high-vol) create predictable pattern shifts that can be exploited.

**Typical indicators:** ADX trend strength, Ichimoku cloud, Wyckoff accumulation/distribution, VIX regime gates, volatility regime classification.

**Regime affinity:** By definition, regime-aware. Different strategies within this family target different regime transitions.

**Exit behavior:** Default exits are adequate. No strong family-level exit preference.

---

### 7. Forecasting

**Mechanism:** Uses divergence, cycles, or embedded state models to predict future price direction.

**Core assumption:** Price contains latent structure (cycles, divergences between price and oscillators, hidden states) that can be extracted and projected forward.

**Typical indicators:** RSI/MACD divergence, Hurst exponent cycles, VIX divergence, hidden state models, unified multi-signal models.

**Regime affinity:** Forecasting strategies tend to be regime-sensitive. Divergence strategies work best at regime inflection points.

**Exit behavior:** Default exits are adequate.

---

## Family Balance

### Herfindahl Concentration Index: 0.1491

The Herfindahl-Hirschman Index (HHI) measures concentration. For 7 equally weighted families, the theoretical minimum is 1/7 = 0.1429. PrimeFold's observed HHI of 0.1491 is within 0.006 of perfect equality.

**Interpretation:** No single family dominates the validated edge set. The system's profitability is not dependent on any one type of market behavior.

### Tier A Distribution by Family

| Family | Tier A Edges | Share |
|---|---|---|
| Forecasting | ~160 | ~20% |
| PrecisionEntry | ~121 | ~15% |
| TrendContinuation | ~119 | ~15% |
| LiquidityVolume | ~118 | ~15% |
| MeanReversion | ~98 | ~12% |
| RegimeContext | ~95 | ~12% |
| Breakout | ~81 | ~10% |

### Why Family Balance Matters

A system that produces edges only from one family is fragile. If markets stop trending, a trend-only system fails. If volatility compresses, a breakout-only system starves.

PrimeFold's near-uniform family distribution means:

1. **Regime resilience.** Different families activate in different regimes.
2. **Correlation diversification.** Families based on different mechanisms produce uncorrelated return streams.
3. **Structural robustness.** The validation methodology is not biased toward any particular market hypothesis.

This is a system-level property, not something that was optimized for. It emerged from testing a mechanistically diverse set of strategies against a broad asset universe.

---

## Taxonomy Governance

Family assignments are based on the primary mechanism of each strategy, not on its empirical performance characteristics. A strategy that happens to perform like a mean-reversion strategy but is mechanistically a breakout detector is classified as Breakout.

Family boundaries are defined once and do not change based on performance data. This prevents the taxonomy from becoming a post-hoc rationalization of whatever happens to work.
