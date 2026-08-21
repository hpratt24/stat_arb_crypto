import pandas as pd
import numpy as np
import statsmodels.api as sm

from config import TCOST_BPS

def compute_ret(ret):
    return ret.mean() * (365 * 24)

def compute_vol(ret):
    return ret.std() * np.sqrt(365 * 24)

def compute_sr(ret):
    return ret.mean() / ret.std() * np.sqrt(365 * 24)

def compute_hit_rate(ret):
    return (ret > 0).mean()

def compute_to(port):
    return (port.fillna(0)-port.shift().fillna(0)).abs().sum(1)

def compute_tcosts(port):
    return (compute_to(port) * TCOST_BPS * 1e-4).mean()

def compute_max_dd(ret):
    cumulative = (1 + ret).cumprod()
    running_max = cumulative.cummax()
    dd = (cumulative - running_max) / running_max
    max_dd = dd.min()

    return max_dd

def btc_corr(ret, px):
    coin_rets = px / px.shift() - 1

    return ret.corr(coin_rets['BTCUSDT'])

def btc_regression(ret, px):
    coin_rets = px / px.shift() - 1

    X = coin_rets['BTCUSDT']
    Y = ret

    df = pd.concat([X.rename('btc_ret'), Y.rename('strat_ret')], axis=1).dropna()

    X = sm.add_constant(df['btc_ret'])
    Y = df['strat_ret']

    results = sm.OLS(Y, X).fit()

    alpha = results.params['const']
    alpha_t_stat = results.tvalues['const']
    beta = results.params['btc_ret']

    return alpha, alpha_t_stat, beta

def eval(port, px):
    gross_results = {}
    net_results = {}

    ret = px / px.shift() - 1

    strat_gross_ret = (port.shift() * ret).sum(axis=1)

    to = compute_to(port)

    strat_net_ret = strat_gross_ret.subtract(to * TCOST_BPS * 1e-4)

    gross_results['Return'] = compute_ret(strat_gross_ret)
    gross_results['Volatility'] = compute_vol(strat_gross_ret)
    gross_results['Sharpe Ratio'] = compute_sr(strat_gross_ret)
    gross_results['Hit Rate'] = compute_hit_rate(strat_gross_ret)
    gross_results['Turnover'] = to.mean()
    gross_results['Max Drawdown'] = compute_max_dd(strat_gross_ret)
    gross_results['Corr(BTC)'] = btc_corr(strat_gross_ret, px)
    gross_alpha, gross_alpha_t_stat, gross_beta = btc_regression(strat_gross_ret, px)
    gross_results['Alpha'] = gross_alpha * (365 * 24)
    gross_results['Alpha T-Stat'] = gross_alpha_t_stat 
    gross_results['Beta'] = gross_beta 

    net_results['Return'] = compute_ret(strat_net_ret)
    net_results['Volatility'] = compute_vol(strat_net_ret)
    net_results['Sharpe Ratio'] = compute_sr(strat_net_ret)
    net_results['Hit Rate'] = compute_hit_rate(strat_net_ret)
    net_results['Turnover'] = to.mean()
    net_results['Max Drawdown'] = compute_max_dd(strat_net_ret)
    net_results['Corr(BTC)'] = btc_corr(strat_net_ret, px)
    net_alpha, net_alpha_t_stat, net_beta = btc_regression(strat_net_ret, px)
    net_results['Alpha'] = net_alpha * (365 * 24)
    net_results['Alpha T-Stat'] = net_alpha_t_stat
    net_results['Beta'] = net_beta

    return gross_results, net_results, strat_gross_ret, strat_net_ret
