import pandas as pd
import numpy as np
import logging

from download_data import configure_logging
from config import NUMERIC_COLUMNS, TIME_COLUMNS

def validate_columns(df):
    req_cols = set(NUMERIC_COLUMNS + TIME_COLUMNS)

    for symbol in df.columns.levels[0]:
            cols = set(df[symbol].columns)
    
            missing_cols = req_cols - cols
    
            if missing_cols:
                logger.error('%s is missing columns: %s', symbol, missing_cols)
                raise ValueError(f"{symbol} is missing columns: {missing_cols}")

    logger.info("Columns successfully validated.")

def validate_dtypes(df):
    for symbol in df.columns.levels[0]:
    
        for col in TIME_COLUMNS:
            if not pd.api.types.is_datetime64_any_dtype(df[(symbol, col)]):
                logger.warning("%s:%s is not datetime. Attempting to convert...", symbol, col)
                try:
                    df[(symbol, col)] = pd.to_datetime(df[(symbol, col)], utc=True)
                except pd.errors.ParserError:
                    logger.error("%s:%s cannot be converted to datetime.", symbol, col)
                    raise
                except ValueError:
                    logger.error("%s:%s datetime conversion failed.", symbol, col)
                    raise
    
        for col in NUMERIC_COLUMNS:
            if not pd.api.types.is_numeric_dtype(df[(symbol, col)]):
                logger.warning("Datatype of %s:%s changed to numeric.", symbol, col)
                df[(symbol, col)] = pd.to_numeric(df[(symbol, col)])

    logger.info("Datatypes successfully validated.")

def check_missing_values(df):
    missing = {}
    
    for symbol in df.columns.levels[0]:
        count = df[symbol].isna().sum().sum()

        if count > 0:
            logger.warning("%s NaN values were dropped in %s.", count, symbol)
            df[symbol] = df[symbol].dropna()

    logger.info("NaN values successfully cleaned.")
    return missing

def check_duplicate_timestamps(df):
    duplicates = {}

    for symbol in df.columns.levels[0]:
        dup = df[(symbol, 'open_time')].duplicated()

        if dup.any():
            duplicates[symbol] = df.loc[dup, (symbol, 'open_time')]
            df[symbol] = df[symbol].drop_duplicates()
            logger.warning("The following duplicate rows were dropped from %s: %s", symbol, duplicates[symbol])

    logger.info("Duplicate rows successfully cleaned.")
    return df

def check_missing_candles(df, freq='1d'):
    gaps = {}

    expected = pd.Timedelta(freq)

    for symbol in df.columns.levels[0]:
        ts = df[(symbol, 'open_time')].sort_values()

        diff = ts.diff()

        missing = diff > expected

        if missing.any():
            gaps[symbol] = pd.DataFrame({
                'previous': ts.shift()[missing],
                'current': ts[missing],
                'gap': diff[missing]
            })
            logger.warning("%s contains missing candles: %s", symbol, gaps[symbol])

    logger.info("Missing candles checked.")
    return gaps

def clean(df):
    validate_columns(df)
    validate_dtypes(df)
    check_missing_values(df)
    df = check_duplicate_timestamps(df)
    check_missing_candles(df)

    logger.info("Data cleaned successfully.")
    return df

def save_cleaned(df):
    df.to_pickle('data/cache/BINANCE_UNIV_1h_cleaned.pk')
    logger.info("Combined cleaned data successfully cached.")

    for symbol in df.columns.levels[0]:
        df[symbol].to_csv(f'data/cleaned/BINANCE_{symbol}_1h_cleaned.csv',index=False)
        logger.info("Cleaned data for %s successfully downloaded.", symbol)

if __name__ == '__main__':
    configure_logging()
    logger = logging.getLogger(__name__)
    df = pd.read_pickle('data/cache/BINANCE_UNIV_1h_raw.pk')
    df_cleaned = clean(df)
    save_cleaned(df_cleaned)
