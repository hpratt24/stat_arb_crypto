import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from config import MA_MIN_TIMES

def plot_basic_xs(gross_port, net_port):
    plt.plot(gross_port.index, gross_port['sr'], marker='o', label='Gross Portfolio')
    plt.plot(net_port.index, net_port['sr'], marker='o', label='Net Portfolio')

    plt.xscale('log')
    plt.yscale('symlog')

    plt.axhline(0, linestyle='--', linewidth=1)

    plt.xlabel('Time Horizon (h)')
    plt.ylabel('Sharpe Ratio')
    plt.title('Simple XS Strategy Sharpe Ratio vs. Time Horizon')

    plt.legend()
    plt.grid()

def plot_past_future_corr(summary_df):
    plt.plot(summary_df.index, summary_df['median'], marker='o', label='Median')
    plt.errorbar(summary_df.index, summary_df['mean'], yerr=(1.96 * summary_df['std'] / np.sqrt(summary_df['n'])), marker='o', label='Mean ± 95% CI')

    plt.xscale('log')

    plt.axhline(0, linestyle='--', linewidth=1)

    plt.xlabel('Time Horizon (h)')
    plt.ylabel('Correlation')
    plt.title('Past-Future Return Correlation vs. Time Horizon')
    plt.legend()

def plot_cumret(btc_rets, rets):
    plt.figure(figsize=(16, 9))

    # Plot cumulative returns for buy and hold BTC strategy
    btc_rets.cumsum().plot(label='Buy and Hold BTC')

    # Plot cumulative returns for all given strategies
    for strat in rets:
        rets[strat].cumsum().plot(
            label=f'Strategy {strat}'
        )

    plt.legend()
    plt.grid()

def plot_signals(strat, port, px, coin):
    plt.figure(figsize=(16,9))

    # Plot cumulative returns of given coin
    plt.plot(px[coin], label=f'Price of {coin}')

    # Plot buy/sell signals
    buy_signals = (port[coin] > 0)
    sell_signals = (port[coin] < 0)
    plt.plot(px[coin][buy_signals], '^', markersize=3, color='green', lw=0, label='Buy Signal')
    plt.plot(px[coin][sell_signals], 'v', markersize=3, color='red', lw=0, label='Sell Signal')

    # Plot moving averages
    if strat['ma_type'] == 'SMA':
        short = px.rolling(strat['t_s'], min_periods=MA_MIN_TIMES[strat['horizon']]).mean()
        long = px.rolling(strat['t_l'], min_periods=strat['t_s']).mean()
    elif strat['ma_type'] == 'EMA':
        short = px.ewm(span=strat['t_s'], min_periods=MA_MIN_TIMES[strat['horizon']], adjust=False).mean()
        long = px.ewm(span=strat['t_l'], min_periods=strat['t_s'], adjust=False).mean()
    plt.plot(short[coin], label=f'Short MA, t = {strat['t_s']}')
    plt.plot(long[coin], label=f'Long MA, t = {strat['t_l']}')

    plt.legend()
    plt.grid()
