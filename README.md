# Statistical Arbitrage in Cryptocurrencies

## 1. Introduction

Momentum and reversal are well-established trading strategies that are present in various financial markets. However, since cryptocurrencies are far newer and less established than traditional fiat currencies, these strategies may behave differently and may also exhibit different performance profiles for different time horizons. 

This project aims to study the relationship between past and future returns at different horizons in order to empirically determine where reversal and momentum exist in the cryptocurrencies. Additionally, these findings will be used to construct trading strategies using simple and exponential moving averages.

## 2. Data

Hourly OHLCV data were collected from Binance from 2022-01-01 through 2026-07-30. 12 of the 20 highest market cap crypto-USDT trading pairs were chosen based on completeness of the available data. The training set is defined from 2022-01-01 through 2024-12-31, and the test set is defined from 2025-01-01 through 2026-07-30. Closing prices were used for all calculations.

Cryptocurrencies can have commissions of around 7 bps. While slippage is unknown and also depends on volume, we assume another 13 bps, resulting in total all-in execution costs of 20 bps for market orders. This figure will be used for all backtests.

## 3. Signal Research

A set of time horizons $h$ ranging from 1 hour to 6 months, specified in hours, was selected to study the presence of momentum and/or reversal across these different horizons as follows,

$$
h \in (1, 2, 4, 6, 8, 12, 18, 24, 36, 48, 60, 72, 120, 168, 336, 504, 720, 1440, 2160, 2880, 4320)
$$

### 3.1. Past-Future Return Correlation

For a given time horizon $h$, past returns are calculated as

$$
r_{t,h} = \frac{P_t}{P_{t-h}} - 1
$$

To test for momentum or reversal for a given time horizon $h$, the past $h$-hour returns were correlated with the future $h$-hour returns for each asset. $corr > 0$ indicates momentum, and $corr < 0$ indicates reversal for a given $h$. The correlation data were then aggregated across coins, and 95% confidence intervals were constructed around the cross-sectional mean correlation. The results are summarized in the following chart,

![Past-Future Return Correlation](figures/past_future_corr.png)

While many of the confidence intervals in the above chart cross the $corr = 0$ line, there are clear regions where $corr < 0$ for time horizons at or below 1 day, and above 1 month. For time horizons longer than 1 day and 1 month or shorter, $corr > 0$. This is evidence for a short-term reversal regime, an intermediate-term momentum regime, and a longer-term reversal regime in the given universe of crypto assets.

### 3.2. Past-Future Return Regression

To reinforce the above result, regression data was also computed. Each crypto asset's past $h$-hour returns were regressed against its future $h$-hour returns. A negative beta suggests reversal, while a positive beta suggests momentum for that coin and that time horizon. The p-values will then be analyzed to determine where there is statistical significance. For this study, $p < 0.1$ is considered statistically significant. HAC (Heteroskedasticity and Autocorrelation Consistent, or Newey-West) standard errors are used to account for the serial correlation present in these regressions. For each regression, the maximum lag is $h$. The regression data are summarized in the following heatmap. Only the beta values with statistically significant p-values are shown.

![Past-Future Return Regression](figures/past_future_regression.png)

While not every coin has a statistically significant p-value in each of the aforementioned reversal and momentum regimes, the regression results support the presence of such regimes. Notably, each coin also appears to behave slightly differently across horizons. Additionally, there are fewer statistically significant beta values in the intermediate-horizon momentum regime that are also spread across fewer coins, suggesting that the evidence for momentum there is not as robust.

## 4. Strategy Research

The strategies developed in this section use a crossover of short and long moving averages, with spans of $t_s$ and $t_l$ respectively, to determine the trading signal. The parameter space $\{(t_s, t_l) \mid t_s < t_l\}$ has the following specifications, one for each observed reversal/momentum regime.

$$
t_{s, r_{short}} \in (1, 2, 3, ... , 24), t_{l, r_{short}} \in (24, 36, 48, ... , 336)
$$

$$
t_{s, m} \in (24, 27, 30, ... , 72), t_{l, m} \in (72, 96, 120, ... , 720)
$$

$$
t_{s, r_{long}} \in (720, 750, 780, ... , 1440), t_{l, r_{long}} \in (1440, 1536, 1632, ... , 4320)
$$

For each strategy, regime, and moving average type, both TS and XS portfolios are evaluated.

### 4.1. Simple Moving Average (SMA) Strategies

#### 4.1.1. TS SMA Signal

For each asset $i$ and time $t$, the time-series signal is defined as the normalized difference between the short- and long-window SMAs (i.e. z-score),

$$
z_{i,t} = \frac{\operatorname{SMA}_{i,t}^{(t_s)} - \operatorname{SMA}_{i,t}^{(t_l)}}{\sigma_{i,t}^{(t_l)}}
$$

where $\sigma_{i,t}^{(t_l)}$ is the rolling standard deviation of asset $i$'s price over the long window $t_l$.

The signals $\{z_{i,t}\}$ are then passed through a tanh function to curtail outliers,

$$
s_{i,t} = \tanh(z_{i,t})
$$

which forms the final trading signal used when determining portfolio weights. Momentum strategies maintain the sign of the signal, while reversal strategies flip the sign of the signal. The signals are then normalized to achieve a fully invested portfolio.

#### 4.1.2. XS SMA Signal

For each asset $i$ and time $t$, the cross-sectional signal is defined as,

$$
s_{i,t} = \frac{\operatorname{SMA}_{i,t}^{(t_s)}}{\operatorname{SMA}_{i,t}^{(t_l)}} - 1
$$

This forms a signal that is scale-invariant with respect to price. Afterward, the signals are ranked across assets, demeaned, and normalized to achieve a dollar-neutral and fully invested portfolio.

### 4.2. Exponential Moving Average (EMA) Strategies

The exponential moving average is defined as,

$$
\operatorname{EMA}_{t}^{(t)} = \alpha P_t + \left(1-\alpha \right)\operatorname{EMA}_{t-1}^{(t)}
$$

where the smoothing factor $\alpha$ is defined as,

$$
\alpha = \frac{2}{t + 1}
$$

for a given EMA.

#### 4.2.1. TS EMA Signal

The TS EMA signal follows the same structure as the TS SMA signal,

$$
z_{i,t} = \frac{\operatorname{EMA}_{i,t}^{(t_s)} - \operatorname{EMA}_{i,t}^{(t_l)}}{\sigma_{i,t}^{(t_l)}}
$$

where $\sigma_{i,t}^{(t_l)}$ is the rolling standard deviation of asset $i$'s price over the long window $t_l$.

The signals $\{z_{i,t}\}$ are then passed through a tanh function to curtail outliers,

$$
s_{i,t} = \tanh(z_{i,t})
$$

which forms the final trading signal used when determining portfolio weights. Momentum strategies maintain the sign of the signal, while reversal strategies flip the sign of the signal. The signals are then normalized to achieve a fully invested portfolio.

#### 4.2.2. XS EMA Signal

The XS EMA signal follows the same structure as the XS SMA signal,

$$
s_{i,t} = \frac{\operatorname{EMA}_{i,t}^{(t_s)}}{\operatorname{EMA}_{i,t}^{(t_l)}} - 1
$$

This forms a signal that is scale-invariant with respect to price. Afterward, the signals are ranked across assets, demeaned, and normalized to achieve a dollar-neutral and fully invested portfolio.

## 5. Backtest

The backtest evaluates both gross and net performance across the selected strategy specifications. The primary performance metrics are:

- Annualized return
- Annualized volatility
- Sharpe ratio
- Hit rate
- Turnover
- Maximum drawdown
- Correlation with BTC buy-and-hold
- BTC regression alpha
- Alpha t-statistic
- BTC beta

The training set is used for signal research and strategy selection. The resulting specifications are then evaluated on the test set without further parameter selection.

The training set was used to determine the following eight strategy specifications that were used in the final out-of-sample evaluation.

| Strategy | Portfolio | Signal | MA | Horizon | $t_s$ | $t_l$ |
|---|---:|---:|---:|---:|---:|---:|
| 1 | TS | Momentum | SMA | Intermediate | 42 | 552 |
| 2 | XS | Momentum | SMA | Intermediate | 54 | 648 |
| 3 | TS | Reversal | SMA | Long | 1440 | 1632 |
| 4 | XS | Reversal | SMA | Long | 1440 | 2112 |
| 5 | TS | Momentum | EMA | Intermediate | 36 | 528 |
| 6 | XS | Momentum | EMA | Intermediate | 72 | 552 | 
| 7 | TS | Reversal | EMA | Long | 1320 | 3552 |
| 8 | XS | Reversal | EMA | Long | 1050 | 4128 |

## 6. Results

Strategy 4, the long-horizon XS Reversal SMA strategy, was the best performing strategy. The test period performance metrics, net of the previously assumed 20 bps transaction cost, are provided below.

| Metric | XS Reversal SMA (Long Horizon) |
|---|---:|
| Annualized Return | 12.13% |
| Annualized Volatility | 20.28% |
| Sharpe Ratio | 0.60 |
| Hit Rate | 44.60% |
| Turnover | 0.21% |
| Maximum Drawdown | -12.93% |
| BTC Correlation | 0.074 |
| BTC Alpha | 12.58% |
| Alpha t-statistic | 0.78 |
| BTC Beta | 0.033 |

Over the test period, BTC buy-and-hold had a net Sharpe ratio of -0.30 and a maximum drawdown of -53.76%, indicating that the above strategy resulted in substantially stronger risk-adjusted performance and lower drawdown than the benchmark. Additionally, this strategy's relatively low BTC correlation and beta suggest that its returns were not primarily driven by exposure to BTC. 

The plot of out-of-sample cumulative returns for all strategies, including BTC buy-and-hold, is shown below.

![Out of Sample Net Returns](figures/out_of_sample_net_returns.png)

Importantly, each of the TS strategies were far less robust out-of-sample compared to their XS counterparts. The TS strategies were found to have much higher correlation to BTC, higher drawdowns, and lower Sharpe ratios. Additionally, the reversal strategies performed better compared to their momentum counterparts. Overall, the results suggest that long-term XS reversal strategies show promise in cryptocurrencies.

## 7. Conclusion

This project finds evidence that the success of momentum and reversal strategies in cryptocurrencies depend heavily on both the time horizon as well as the portfolio type. While the results show potential for long-term XS reversal strategies in cryptocurrencies, further investigation is necessary to determine statistical significance, parameter stability, and strategy performance in changing market regimes. More work could also be done to improve the robustness of the TS signals and simultaneously limit exposure of TS strategies to BTC. Additionally, the relatively small universe of just 12 coins means that the momentum and reversal effects uncovered in this project may not hold across a broader universe of cryptocurrencies, and a more dynamic approach to universe selection will help avoid survivorship bias. 