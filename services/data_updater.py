import datetime
import logging
from models.database import get_db
from services.tushare_service import (
    fetch_stock_basic, fetch_daily, fetch_daily_basic, fetch_adj_factor
)

def ensure_stock_basic():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM stock_basic")
    count = c.fetchone()[0]
    if count == 0:
        logging.info("正在从 Tushare 获取股票基本信息...")
        try:
            df = fetch_stock_basic()
            if df is not None and not df.empty:
                df.to_sql('stock_basic', conn, if_exists='append', index=False)
                logging.info(f"已存入 {len(df)} 只股票基本信息")
        except Exception as e:
            logging.error(f"获取股票基本信息失败: {e}")
    conn.close()

def update_stock_daily(ts_code, end_date=None):
    if end_date is None:
        end_date = datetime.date.today().strftime('%Y%m%d')
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT MAX(trade_date) FROM daily WHERE ts_code=?", (ts_code,))
    last_date = c.fetchone()[0]
    start_date = (datetime.datetime.strptime(last_date, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d') if last_date else '20100101'
    if start_date > end_date:
        conn.close()
        return
    try:
        df = fetch_daily(ts_code, start_date, end_date)
        if df is not None and not df.empty:
            df.to_sql('daily', conn, if_exists='append', index=False)
            logging.debug(f"{ts_code} 日线更新 {len(df)} 条")
    except Exception as e:
        logging.error(f"更新 {ts_code} 日线失败: {e}")
    conn.commit()
    conn.close()

def update_stock_daily_basic(ts_code, end_date=None):
    if end_date is None:
        end_date = datetime.date.today().strftime('%Y%m%d')
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT MAX(trade_date) FROM daily_basic WHERE ts_code=?", (ts_code,))
    last_date = c.fetchone()[0]
    start_date = (datetime.datetime.strptime(last_date, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d') if last_date else '20100101'
    if start_date > end_date:
        conn.close()
        return
    try:
        df = fetch_daily_basic(ts_code, start_date, end_date)
        if df is not None and not df.empty:
            df.to_sql('daily_basic', conn, if_exists='append', index=False)
            logging.debug(f"{ts_code} 每日指标更新 {len(df)} 条")
    except Exception as e:
        logging.error(f"更新 {ts_code} 每日指标失败: {e}")
    conn.commit()
    conn.close()

def update_all_daily():
    today = datetime.date.today().strftime('%Y%m%d')
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT ts_code FROM stock_basic")
    codes = [row[0] for row in c.fetchall()]
    conn.close()
    updated = 0
    for code in codes:
        try:
            update_stock_daily(code, today)
            update_stock_daily_basic(code, today)   # 关键：同时更新市值数据
            updated += 1
        except Exception as e:
            logging.error(f"更新 {code} 失败: {e}")
    logging.info(f"全量更新完成，共处理 {updated} 只股票")
    return updated