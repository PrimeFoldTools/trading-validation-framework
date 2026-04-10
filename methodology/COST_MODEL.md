# Transaction Cost Model

This document describes how PrimeFold models execution costs in backtesting. The cost model is designed to be conservative — it is better to reject a real edge due to overstated costs than to promote a fake edge due to understated costs.

---

## Per-Asset-Class Defaults

| Asset Class | Round-Trip Cost | Components |
|---|---|---|
| US Equities | 0.04% | Commission + half-spread |
| US ETFs | 0.04% | Commission + half-spread |
| Canadian Equities | 0.06% | Higher commission structure |
| Crypto (major pairs) | 0.29% | Maker/taker fees + spread |
| Crypto (altcoins) | 0.65% | Wider spreads, thinner books |
| Commodities (via ETF) | 0.04% | Same as equity ETF |

These are baseline execution costs applied as `exec_cost_pct = commission + spread/2`. Slippage is modeled separately.

---

## Slippage Model

Slippage is applied directly to entry and exit prices, not added to the cost percentage. This prevents double-counting.

**Iron threshold slippage:** 0.20% (conservative flat rate applied uniformly during the iron filter stage).

**Per-asset slippage (advanced):** A volume-aware model adjusts slippage based on average daily dollar volume:
- High liquidity (>$50M/day): 0.02-0.05%
- Medium liquidity ($5M-$50M/day): 0.05-0.10%
- Low liquidity ($500K-$5M/day): 0.10-0.20%
- Micro liquidity (<$500K/day): 0.20%+

The flat 0.20% threshold used for iron qualification is deliberately conservative — it approximates worst-case execution for the entire universe.

---

## Entry Model

**Next-bar entry.** When a signal fires on bar N, the entry is executed at the open of bar N+1, adjusted for slippage. This eliminates same-bar look-ahead bias, which is the most common and most dangerous form of backtest inflation.

Many retail backtesting platforms default to same-bar entry (signal and execution on the same bar). This produces unrealistically favorable fills because the signal is generated using information that includes the bar's close, but the simulated entry occurs at a price available earlier in the bar.

---

## Exit Model

### ATR-Based Stops and Targets

- **Stop loss:** 2.0x ATR below entry (long) or above entry (short)
- **Profit target:** 6.0x ATR above entry (long) or below entry (short)
- **ATR calculation:** Wilder's RMA (Relative Moving Average), which produces a smoother, less reactive ATR than a simple moving average

The asymmetric 2:6 stop-to-target ratio reflects a deliberate design choice: cut losses at 2 ATR, let winners run to 6 ATR. This was validated against 5 family-specific exit archetypes.

### Signal Exits

In addition to stop/target exits, strategies may generate explicit exit signals. Signal-based exits receive slippage adjustment; stop and target exits execute at the exact price level (limit orders in live trading).

---

## Warmup Period

The first 200 bars of each asset/timeframe combination are excluded from trading and statistics. This ensures:

1. All technical indicators have sufficient data to initialize
2. ATR has stabilized
3. Regime classifiers have a baseline

No trades, no signals, and no statistics are computed during the warmup period.

---

## Iron Threshold

An edge qualifies as "iron" (friction-surviving) if it meets both criteria simultaneously:

- **Profit factor >= 1.5** at 0.20% slippage
- **Total trades >= 10**

The PF >= 1.5 threshold (not 1.0) provides a margin of safety. A PF of 1.1 after costs is technically profitable but leaves no room for model error, execution degradation, or regime change. The 1.5 floor ensures edges have meaningful economic significance, not just statistical significance.

The trades >= 10 floor prevents single-trade or few-trade anomalies from entering the dataset. Even a PF of 5.0 on 3 trades is statistically meaningless.

---

## Quality Threshold

Iron edges are further filtered to "quality iron" by adding:

- **Trades >= 20** (stronger statistical sample)
- **PF <= 10** (caps outlier artifacts — a PF of 50 usually indicates near-zero gross loss, not genuine edge)

---

## What the Cost Model Does NOT Do

- **Does not model market impact.** Position sizing relative to average volume is not simulated. This is appropriate for retail-scale positions but would need extension for institutional-scale deployment.
- **Does not model overnight funding costs.** Relevant for leveraged products and crypto perpetuals; not material for unleveraged equity positions held for days to weeks.
- **Does not model exchange-specific fee tiers.** Volume-based fee discounts (e.g., Binance VIP tiers) are not applied. The model uses standard retail fee schedules.
