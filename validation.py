"""
Trading Validation Framework — 7-layer strategy validation.

Professional-grade tests for trading strategy robustness:
  1. Out-of-Sample 70/30 split
  2. Walk-Forward Efficiency
  3. Monte Carlo Permutation
  4. Bootstrap Confidence Intervals
  5. Double Friction Stress Test
  6. Regime Segmentation
  7. Parameter Stability

Usage:
    from validation import validate_strategy
    results = validate_strategy(signal_fn, data, "SPY", "1d")
"""
import numpy as np
import pandas as pd
from typing import Callable, Dict, Any, Optional


def _compute_pf(pnls):
    """Compute profit factor from P&L array."""
    wins = pnls[pnls > 0].sum()
    losses = abs(pnls[pnls <= 0].sum())
    return wins / losses if losses > 0 else 99.0


def _simple_backtest(df, signal_fn, commission_pct=0.1,
                     atr_stop_mult=2.0, atr_target_mult=3.0):
    """Minimal vectorized backtest. Returns trade P&L array."""
    signals = signal_fn(df)
    c = df['close'].values
    h = df['high'].values
    l = df['low'].values
    n = len(df)

    # ATR
    prev_c = np.roll(c, 1)
    prev_c[0] = c[0]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    atr = pd.Series(tr).ewm(alpha=1/14, adjust=False).mean().values

    long_e = signals.get('long_entry', pd.Series(False, index=df.index)).values
    short_e = signals.get('short_entry', pd.Series(False, index=df.index)).values

    trades = []
    pos = 0
    entry = stop = target = 0.0

    for i in range(200, n):
        if pos == 0:
            if long_e[i]:
                pos, entry = 1, c[i]
                stop = entry - atr_stop_mult * atr[i]
                target = entry + atr_target_mult * atr[i]
            elif short_e[i]:
                pos, entry = -1, c[i]
                stop = entry + atr_stop_mult * atr[i]
                target = entry - atr_target_mult * atr[i]
        elif pos == 1:
            if l[i] <= stop:
                trades.append((stop - entry) / entry * 100 - commission_pct * 2)
                pos = 0
            elif h[i] >= target:
                trades.append((target - entry) / entry * 100 - commission_pct * 2)
                pos = 0
        elif pos == -1:
            if h[i] >= stop:
                trades.append((entry - stop) / entry * 100 - commission_pct * 2)
                pos = 0
            elif l[i] <= target:
                trades.append((entry - target) / entry * 100 - commission_pct * 2)
                pos = 0

    return np.array(trades) if trades else np.array([0.0])


# ============================================================================
# LAYER 1: OUT-OF-SAMPLE SPLIT
# ============================================================================
def oos_split(df, signal_fn, commission_pct=0.1, split=0.7):
    """Train/test split. Returns IS and OOS profit factors."""
    idx = int(len(df) * split)
    df_is = df.iloc[:idx]
    df_oos = df.iloc[idx:]

    if len(df_is) < 200 or len(df_oos) < 50:
        return {"is_pf": 0, "oos_pf": 0, "ratio": 0, "passed": False}

    is_trades = _simple_backtest(df_is, signal_fn, commission_pct)
    oos_trades = _simple_backtest(df_oos, signal_fn, commission_pct)

    is_pf = _compute_pf(is_trades)
    oos_pf = _compute_pf(oos_trades)
    ratio = oos_pf / is_pf if is_pf > 0 else 0

    return {
        "is_pf": round(is_pf, 3),
        "oos_pf": round(oos_pf, 3),
        "ratio": round(ratio, 3),
        "passed": oos_pf > 1.0 and ratio > 0.5,
    }


# ============================================================================
# LAYER 2: WALK-FORWARD EFFICIENCY
# ============================================================================
def walk_forward(df, signal_fn, n_folds=5, commission_pct=0.1):
    """Rolling walk-forward validation."""
    fold_size = len(df) // (n_folds + 1)
    is_pfs, oos_pfs = [], []

    for i in range(n_folds):
        start = i * fold_size
        mid = start + fold_size
        end = mid + fold_size
        if end > len(df):
            break

        is_trades = _simple_backtest(df.iloc[start:mid], signal_fn, commission_pct)
        oos_trades = _simple_backtest(df.iloc[mid:end], signal_fn, commission_pct)

        if len(is_trades) >= 3 and len(oos_trades) >= 2:
            is_pfs.append(_compute_pf(is_trades))
            oos_pfs.append(_compute_pf(oos_trades))

    if not is_pfs or not oos_pfs:
        return {"wfe": 0, "passed": False}

    wfe = np.mean(oos_pfs) / np.mean(is_pfs) if np.mean(is_pfs) > 0 else 0
    return {
        "is_avg": round(np.mean(is_pfs), 3),
        "oos_avg": round(np.mean(oos_pfs), 3),
        "wfe": round(wfe, 3),
        "passed": wfe > 0.5,
    }


# ============================================================================
# LAYER 3: MONTE CARLO PERMUTATION
# ============================================================================
def monte_carlo(df, signal_fn, n_sims=10000, commission_pct=0.1):
    """Shuffle trade P&L and compare actual PF to random."""
    trades = _simple_backtest(df, signal_fn, commission_pct)
    if len(trades) < 10:
        return {"p_value": 1.0, "percentile": 0, "passed": False}

    actual_pf = _compute_pf(trades)
    sim_pfs = []
    for _ in range(n_sims):
        shuffled = np.random.permutation(trades)
        sample = shuffled[:max(10, len(shuffled) // 2)]
        sim_pfs.append(_compute_pf(sample))

    sim_pfs = np.array(sim_pfs)
    percentile = (sim_pfs < actual_pf).mean() * 100
    p_value = 1 - percentile / 100

    return {
        "actual_pf": round(actual_pf, 3),
        "p_value": round(p_value, 4),
        "percentile": round(percentile, 1),
        "passed": p_value < 0.05,
    }


# ============================================================================
# LAYER 4: BOOTSTRAP CONFIDENCE INTERVALS
# ============================================================================
def bootstrap_ci(df, signal_fn, n_bootstrap=5000, confidence=0.95, commission_pct=0.1):
    """Resample trades for confidence interval on PF."""
    trades = _simple_backtest(df, signal_fn, commission_pct)
    if len(trades) < 10:
        return {"lower": 0, "upper": 0, "passed": False}

    boot_pfs = []
    for _ in range(n_bootstrap):
        sample = np.random.choice(trades, size=len(trades), replace=True)
        boot_pfs.append(_compute_pf(sample))

    alpha = (1 - confidence) / 2
    lower = np.percentile(boot_pfs, alpha * 100)
    upper = np.percentile(boot_pfs, (1 - alpha) * 100)

    return {
        "lower": round(lower, 3),
        "upper": round(upper, 3),
        "median": round(np.median(boot_pfs), 3),
        "passed": lower > 1.0,
    }


# ============================================================================
# LAYER 5: DOUBLE FRICTION
# ============================================================================
def double_friction(df, signal_fn, base_commission=0.1):
    """Test with 2x commissions + slippage."""
    normal = _simple_backtest(df, signal_fn, base_commission)
    stressed = _simple_backtest(df, signal_fn, base_commission * 3)  # 3x = double + slippage

    normal_pf = _compute_pf(normal)
    stressed_pf = _compute_pf(stressed)

    return {
        "normal_pf": round(normal_pf, 3),
        "stressed_pf": round(stressed_pf, 3),
        "degradation": round(1 - stressed_pf / normal_pf, 3) if normal_pf > 0 else 1.0,
        "passed": stressed_pf > 1.0,
    }


# ============================================================================
# LAYER 6: REGIME SEGMENTATION
# ============================================================================
def regime_segmentation(df, signal_fn, commission_pct=0.1):
    """PF per market regime (bull/bear/crisis/normal)."""
    close = df['close']
    ret_20 = close.pct_change(20)
    vol_20 = close.pct_change().rolling(20).std()

    bull = ret_20 > 0.02
    bear = ret_20 < -0.02
    crisis = vol_20 > vol_20.quantile(0.9)
    normal = ~bull & ~bear & ~crisis

    trades_with_regime = []
    signals = signal_fn(df)
    c = df['close'].values
    h, l = df['high'].values, df['low'].values
    n = len(df)

    prev_c = np.roll(c, 1)
    prev_c[0] = c[0]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    atr = pd.Series(tr).ewm(alpha=1/14, adjust=False).mean().values

    long_e = signals.get('long_entry', pd.Series(False, index=df.index)).values
    short_e = signals.get('short_entry', pd.Series(False, index=df.index)).values

    pos = 0
    entry = stop = target = entry_bar = 0

    for i in range(200, n):
        if pos == 0:
            if long_e[i]:
                pos, entry, entry_bar = 1, c[i], i
                stop = entry - 2.0 * atr[i]
                target = entry + 3.0 * atr[i]
            elif short_e[i]:
                pos, entry, entry_bar = -1, c[i], i
                stop = entry + 2.0 * atr[i]
                target = entry - 3.0 * atr[i]
        elif pos == 1:
            exited = False
            if l[i] <= stop:
                pnl = (stop - entry) / entry * 100 - commission_pct * 2
                exited = True
            elif h[i] >= target:
                pnl = (target - entry) / entry * 100 - commission_pct * 2
                exited = True
            if exited:
                regime = "crisis" if crisis.iloc[entry_bar] else "bull" if bull.iloc[entry_bar] else "bear" if bear.iloc[entry_bar] else "normal"
                trades_with_regime.append({"pnl": pnl, "regime": regime})
                pos = 0
        elif pos == -1:
            exited = False
            if h[i] >= stop:
                pnl = (entry - stop) / entry * 100 - commission_pct * 2
                exited = True
            elif l[i] <= target:
                pnl = (entry - target) / entry * 100 - commission_pct * 2
                exited = True
            if exited:
                regime = "crisis" if crisis.iloc[entry_bar] else "bull" if bull.iloc[entry_bar] else "bear" if bear.iloc[entry_bar] else "normal"
                trades_with_regime.append({"pnl": pnl, "regime": regime})
                pos = 0

    result = {}
    for regime in ["bull", "bear", "crisis", "normal"]:
        pnls = [t['pnl'] for t in trades_with_regime if t['regime'] == regime]
        if pnls:
            result[regime] = {"pf": round(_compute_pf(np.array(pnls)), 3), "trades": len(pnls)}
        else:
            result[regime] = {"pf": 0, "trades": 0}

    profitable_regimes = sum(1 for v in result.values() if v['pf'] > 1.0)
    return {
        "regimes": result,
        "profitable_regimes": profitable_regimes,
        "passed": profitable_regimes >= 2,
    }


# ============================================================================
# LAYER 7: PARAMETER STABILITY
# ============================================================================
def parameter_stability(df, signal_fn, commission_pct=0.1):
    """Test ATR stop/target sensitivity — are we on a plateau?"""
    results = {}
    for stop in [1.5, 2.0, 2.5, 3.0]:
        for target in [3.0, 4.0, 5.0, 6.0, 7.0, 8.0]:
            trades = _simple_backtest(df, signal_fn, commission_pct, stop, target)
            if len(trades) >= 5:
                results[(stop, target)] = _compute_pf(trades)

    if not results:
        return {"profitable_cells": 0, "total_cells": 0, "is_plateau": False}

    profitable = sum(1 for pf in results.values() if pf > 1.0)
    total = len(results)

    return {
        "profitable_cells": profitable,
        "total_cells": total,
        "plateau_pct": round(profitable / total * 100, 1) if total > 0 else 0,
        "is_plateau": profitable / total > 0.5 if total > 0 else False,
        "best_config": max(results, key=results.get) if results else None,
        "best_pf": round(max(results.values()), 3) if results else 0,
        "passed": profitable / total > 0.3 if total > 0 else False,
    }


# ============================================================================
# COMPOSITE VALIDATION
# ============================================================================
def validate_strategy(
    signal_fn: Callable,
    data: pd.DataFrame,
    symbol: str = "",
    timeframe: str = "",
    commission_pct: float = 0.1,
    verbose: bool = True,
) -> Dict[str, Any]:
    """
    Run all 7 validation layers on a strategy.

    Parameters
    ----------
    signal_fn : callable
        Function that takes a DataFrame and returns dict with
        'long_entry', 'short_entry' boolean Series.
    data : DataFrame
        OHLCV data with columns: open, high, low, close, volume.
    symbol : str
        Asset symbol (for display only).
    timeframe : str
        Timeframe (for display only).
    commission_pct : float
        Commission per side (default 0.1%).
    verbose : bool
        Print results as they run.

    Returns
    -------
    dict with all validation results and composite grade.
    """
    results = {"symbol": symbol, "timeframe": timeframe}

    if verbose:
        print(f"\nValidating: {symbol} {timeframe}")
        print("=" * 50)

    # Layer 1
    results["oos"] = oos_split(data, signal_fn, commission_pct)
    if verbose:
        print(f"  1. OOS Split:     IS={results['oos']['is_pf']:.2f} OOS={results['oos']['oos_pf']:.2f} "
              f"{'PASS' if results['oos']['passed'] else 'FAIL'}")

    # Layer 2
    results["wfe"] = walk_forward(data, signal_fn, commission_pct=commission_pct)
    if verbose:
        print(f"  2. Walk-Forward:  WFE={results['wfe']['wfe']:.1%} "
              f"{'PASS' if results['wfe']['passed'] else 'FAIL'}")

    # Layer 3
    results["mc"] = monte_carlo(data, signal_fn, commission_pct=commission_pct)
    if verbose:
        print(f"  3. Monte Carlo:   p={results['mc']['p_value']:.4f} "
              f"{'PASS' if results['mc']['passed'] else 'FAIL'}")

    # Layer 4
    results["bootstrap"] = bootstrap_ci(data, signal_fn, commission_pct=commission_pct)
    if verbose:
        print(f"  4. Bootstrap CI:  [{results['bootstrap']['lower']:.2f}, {results['bootstrap']['upper']:.2f}] "
              f"{'PASS' if results['bootstrap']['passed'] else 'FAIL'}")

    # Layer 5
    results["friction"] = double_friction(data, signal_fn, commission_pct)
    if verbose:
        print(f"  5. Friction:      Normal={results['friction']['normal_pf']:.2f} "
              f"2x={results['friction']['stressed_pf']:.2f} "
              f"{'PASS' if results['friction']['passed'] else 'FAIL'}")

    # Layer 6
    results["regime"] = regime_segmentation(data, signal_fn, commission_pct)
    if verbose:
        for regime, data_r in results['regime']['regimes'].items():
            print(f"  6. Regime {regime:>7s}: PF={data_r['pf']:.2f} ({data_r['trades']}T)")

    # Layer 7
    results["stability"] = parameter_stability(data, signal_fn, commission_pct)
    if verbose:
        print(f"  7. Stability:     {results['stability']['plateau_pct']:.0f}% profitable "
              f"{'PLATEAU' if results['stability']['is_plateau'] else 'SPIKE'}")

    # Composite score
    score = 0
    tests_passed = 0
    total_tests = 7

    if results["oos"]["passed"]: score += 15; tests_passed += 1
    if results["wfe"]["passed"]: score += 15; tests_passed += 1
    if results["mc"]["passed"]: score += 15; tests_passed += 1
    if results["bootstrap"]["passed"]: score += 15; tests_passed += 1
    if results["friction"]["passed"]: score += 15; tests_passed += 1
    if results["regime"]["passed"]: score += 10; tests_passed += 1
    if results["stability"]["passed"]: score += 15; tests_passed += 1

    grade = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 55 else "D" if score >= 40 else "F"

    results["score"] = score
    results["grade"] = grade
    results["tests_passed"] = tests_passed
    results["total_tests"] = total_tests

    if verbose:
        print(f"\n  GRADE: {grade} ({score}/100) — {tests_passed}/{total_tests} tests passed")

    return results
