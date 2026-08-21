import pandas as pd
from binance.client import Client as bnb_client
from datetime import datetime
import logging

from config import UNIV, COLUMNS, FLOAT_COLUMNS, INT_COLUMNS

def configure_logging():
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        filename='logs/main.log'
    )

def format_binance(data):  
    df = pd.DataFrame(data,columns = COLUMNS)
        
    # Convert from Unix timestamp
    df['open_time'] = df['open_time'].map(lambda x: datetime.fromtimestamp(x/1000))
    df['close_time'] = df['close_time'].map(lambda x: datetime.fromtimestamp(x/1000))

    # Ensure numeric OHLCV outputs
    df[FLOAT_COLUMNS] = df[FLOAT_COLUMNS].apply(pd.to_numeric)
    df[INT_COLUMNS] = df[INT_COLUMNS].apply(pd.to_numeric)

    return df

def download_data(start, end, interval, univ=UNIV):
    client = bnb_client(tld='US')

    data = {}

    for symbol in univ:
        px = client.get_historical_klines(symbol,interval,start,end)
        data[symbol] = format_binance(px)

        data[symbol].to_csv(f'data/raw/BINANCE_{symbol}_1h_raw.csv',index=False)

        logger.info("Raw data for %s successfully downloaded.", symbol)

    df = pd.concat(data,axis=1)
    df.to_pickle('data/cache/BINANCE_UNIV_1h_raw.pk')

    logger.info("Combined raw data successfully cached.")

if __name__ == '__main__':
    configure_logging()
    logger = logging.getLogger(__name__)
    download_data('2022-01-01','2026-07-31','1h')
