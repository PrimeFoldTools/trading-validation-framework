"""
Example: Validate a simple moving average crossover strategy.
Shows how to use the validation framework with any strategy.
"""
import pandas as pd
import numpy as np
from validation import validate_strategy

# Example: Simple MA crossover strategy
def ma_crossover(df, fast=20, slow=50):
    """Basic moving average crossover. For demonstration only."""
    close = df['close']
    fast_ma = close.rolling(fast).mean()
    slow_ma = close.rolling(slow).mean()

    long_entry = (fast_ma > slow_ma) & (fast_ma.shift(1) <= slow_ma.shift(1))
    short_entry = (fast_ma < slow_ma) & (fast_ma.shift(1) >= slow_ma.shift(1))

    return {
        "long_entry": long_entry.fillna(False),
        "short_entry": short_entry.fillna(False),
        "long_exit": short_entry.fillna(False),
        "short_exit": long_entry.fillna(False),
    }


if __name__ == "__main__":
    # Load some data (using yfinance)
    try:
        import yfinance as yf
        data = yf.download("SPY", period="5y", interval="1d", progress=False)
        data.columns = [c.lower() for c in data.columns]
    except ImportError:
        print("pip install yfinance to run this example")
        exit()

    # Validate
    results = validate_strategy(
        signal_fn=ma_crossover,
        data=data,
        symbol="SPY",
        timeframe="1d",
    )

    print(f"\nVerdict: {'Trade it' if results['grade'] in ['A', 'B'] else 'Do NOT trade it'}")
