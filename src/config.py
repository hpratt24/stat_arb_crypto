# For Strategies and Performance Evaluation

HORIZON = [1, 2, 4, 6, 8, 12, 18, 24, 36, 48, 60, 72, 120, 168, 336, 504, 720, 1440, 2160, 2880, 4320]

TCOST_BPS = 20

STRATS = [
    ('TS', 'm', 'SMA', 'mid',  42,  552),
    ('XS', 'm', 'SMA', 'mid',  54,  648),
    ('TS', 'r', 'SMA', 'long', 1440, 1632),
    ('XS', 'r', 'SMA', 'long', 1440, 2112),
    ('TS', 'm', 'EMA', 'mid',  36,  528),
    ('XS', 'm', 'EMA', 'mid',  72,  552),
    ('TS', 'r', 'EMA', 'long', 1320, 3552),
    ('XS', 'r', 'EMA', 'long', 1050, 4128),
]

MA_MIN_TIMES = {
    'short' : 1,
    'mid' : 24,
    'long' : 720,
}

# For Data Download

UNIV = [
    'BTCUSDT','ETHUSDT','BNBUSDT','SOLUSDT',
    'DOGEUSDT','XLMUSDT','ADAUSDT','UNIUSDT',
    'LTCUSDT','AVAXUSDT','SHIBUSDT','DOTUSDT',
    #'XRPUSDT','TRXUSDT','ZECUSDT','LINKUSDT',
    #'HBARUSDT','SUIUSDT','NEARUSDT','AAVEUSDT'
]

COLUMNS = [
    'open_time',
    'open',
    'high',
    'low',
    'close',
    'volume',
    'close_time',
    'quote_volume',
    'num_trades',
    'taker_base_volume',
    'taker_quote_volume',
    'ignore',
]

FLOAT_COLUMNS = [
    'open',
    'high',
    'low',
    'close',
    'volume',
    'quote_volume',
    'taker_base_volume',
    'taker_quote_volume',
]

INT_COLUMNS = [
    'num_trades',
    'ignore',
]

# For Data Cleaning

NUMERIC_COLUMNS = [
    'open',
    'high',
    'low',
    'close',
    'volume',
    'quote_volume',
    'num_trades',
    'taker_base_volume',
    'taker_quote_volume',
    'ignore',
]

TIME_COLUMNS = [
    'open_time',
    'close_time',
]
