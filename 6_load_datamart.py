# 6_load_datamart.py
import pandas as pd, os
import mysql.connector
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

DB_HOST = os.getenv('DB_HOST','localhost')
DB_USER = os.getenv('DB_USER','root')
DB_PASSWORD = os.getenv('DB_PASSWORD','long')
DB_DATAMART = os.getenv('DB_DATAMART_DB','db_datamart')
DB_DWH = os.getenv('DB_DWH_DB','db_dwh')

def load_datamart():
    agg_dir = r'C:\Users\hoang\Documents\Zalo Received Files\GiaVang\data/aggregate'
    files = sorted([f for f in os.listdir(agg_dir) if f.endswith('.csv')])
    if not files:
        raise SystemExit('No aggregate CSVs found in data/aggregate')

    conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_DATAMART)
    cursor = conn.cursor()

    daily_files = [f for f in files if 'daily' in f]
    for f in daily_files:
        df = pd.read_csv(os.path.join(agg_dir,f))
        for _, r in df.iterrows():
            cursor.execute(f"""INSERT INTO mart_daily_gold_summary(date_key, gold_type_id, avg_buy_price, avg_sell_price, last_updated_time)
                VALUES (%s,
                        (SELECT gold_type_id FROM {DB_DWH}.dim_gold_type WHERE gold_type=%s),
                        %s, %s, %s)""", (
                int(r['date_key']),
                r['gold_type'],
                r['buy_price'],
                r['sell_price'],
                datetime.utcnow()
            ))

    region_files = [f for f in files if 'region_price_trend' in f]
    for f in region_files:
        df = pd.read_csv(os.path.join(agg_dir,f))
        for _, r in df.iterrows():
            cursor.execute(f"""INSERT INTO mart_region_price_trend(date_key, region_id, gold_type_id, buy_price, sell_price, updated_time)
                VALUES (%s,
                       (SELECT region_id FROM {DB_DWH}.dim_region WHERE region_name=%s),
                       (SELECT gold_type_id FROM {DB_DWH}.dim_gold_type WHERE gold_type=%s),
                       %s, %s, %s)""", (
                int(r['date_key']),
                r['region'],
                r['gold_type'],
                r['buy_price'],
                r['sell_price'],
                datetime.utcnow()
            ))

    conn.commit()
    cursor.close()
    conn.close()
    print('Loaded datamart tables')

if __name__ == '__main__':
    load_datamart()
