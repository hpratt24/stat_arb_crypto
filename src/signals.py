import pandas as pd
import numpy as np

def create_signals_sma(px, short_time, long_time, strat_type, min_time, reversal=True):
    short_sma = px.rolling(short_time, min_periods=min_time).mean() # Short SMA
    long_sma = px.rolling(long_time, min_periods=short_time).mean() # Long SMA

    if strat_type == 'TS':
        # 1. Compute the z-score of each coin's price.
        signal = (short_sma - long_sma) / px.rolling(long_time, min_periods=short_time).std()

        # 2. Pass each z-score through a tanh function, which is robust to outliers. 
        # Flip the signals if implementing a reversal strategy.
        port = -np.tanh(signal) if reversal == True else np.tanh(signal)

    elif strat_type == 'XS':
        signal = short_sma / long_sma - 1

        # 1. Rank the signals at any given time point.
        # Flip the signals if implementing a reversal strategy.
        ranked = -signal.rank(axis=1) if reversal == True else signal.rank(axis=1)

        # 2. Demean to achieve dollar neutrality.
        port = ranked.subtract(ranked.mean(axis=1), axis=0)

    # Normalize to achieve a fully invested portfolio.
    port = port.div(port.abs().sum(axis=1), axis=0)

    return signal, port

def create_signals_ema(px, short_time, long_time, strat_type, min_time, reversal=True):
    short_ema = px.ewm(span=short_time, min_periods=min_time, adjust=False).mean() # Short EMA
    long_ema = px.ewm(span=long_time, min_periods=short_time, adjust=False).mean() # Long EMA

    if strat_type == 'TS':
        # 1. Compute the z-score of each coin's price.
        signal = (short_ema - long_ema) / px.rolling(long_time, min_periods=short_time).std()

        # 2. Pass each z-score through a tanh function, which is robust to outliers. 
        # Flip the signals if implementing a reversal strategy.
        port = -np.tanh(signal) if reversal == True else np.tanh(signal)

    elif strat_type == 'XS':
        signal = short_ema / long_ema - 1

        # 1. Rank the signals at any given time point.
        # Flip the signals if implementing a reversal strategy.
        ranked = -signal.rank(axis=1) if reversal == True else signal.rank(axis=1)

        # 2. Demean to achieve dollar neutrality.
        port = ranked.subtract(ranked.mean(axis=1), axis=0)

    # Normalize to achieve a fully invested portfolio.
    port = port.div(port.abs().sum(axis=1), axis=0)

    return signal, port