import sqlite3
import os
import time
from config import DB_PATH

def get_db():
    """获取数据库连接，设置超时并启用 WAL 模式"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    # 设置超时时间为 30 秒，避免立即报锁错误
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    # 启用 WAL 模式，提升并发读写性能
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    # 股票基本信息表
    c.execute('''CREATE TABLE IF NOT EXISTS stock_basic (
        ts_code TEXT PRIMARY KEY,
        symbol TEXT,
        name TEXT,
        area TEXT,
        industry TEXT,
        cnspell TEXT,
        market TEXT,
        list_date TEXT,
        act_name TEXT,
        act_ent_type TEXT
    )''')
    
    # 日线行情表
    c.execute('''CREATE TABLE IF NOT EXISTS daily (
        ts_code TEXT,
        trade_date TEXT,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        pre_close REAL,
        change REAL,
        pct_chg REAL,
        vol REAL,
        amount REAL,
        PRIMARY KEY (ts_code, trade_date)
    )''')
    
    # 复权因子表
    c.execute('''CREATE TABLE IF NOT EXISTS adj_factor (
        ts_code TEXT,
        trade_date TEXT,
        adj_factor REAL
    )''')
    
    # 每日指标表
    c.execute('''CREATE TABLE IF NOT EXISTS daily_basic (
        ts_code TEXT,
        trade_date TEXT,
        pe REAL,
        pb REAL,
        turnover_rate REAL,
        total_mv REAL,
        circ_mv REAL,
        close REAL,
        dv_ratio REAL,
        dv_ttm REAL,
        float_share REAL,
        free_share REAL,
        pe_ttm REAL,
        ps REAL,
        ps_ttm REAL,
        total_share REAL,
        turnover_rate_f REAL,
        volume_ratio REAL
    )''')
    
    # 交易日历表
    c.execute('''CREATE TABLE IF NOT EXISTS trade_cal (
        exchange TEXT,
        cal_date TEXT,
        is_open INTEGER,
        pretrade_date TEXT
    )''')
    
    # 自定义板块表
    c.execute('''CREATE TABLE IF NOT EXISTS board (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        create_date TEXT
    )''')
    
    # 板块成分股表
    c.execute('''CREATE TABLE IF NOT EXISTS board_stock (
        board_id INTEGER,
        ts_code TEXT,
        add_date TEXT,
        PRIMARY KEY (board_id, ts_code)
    )''')
    
    # 板块指数表
    c.execute('''CREATE TABLE IF NOT EXISTS board_index (
        board_id INTEGER,
        trade_date TEXT,
        index_value REAL,
        PRIMARY KEY (board_id, trade_date)
    )''')
    
    conn.commit()
    conn.close()