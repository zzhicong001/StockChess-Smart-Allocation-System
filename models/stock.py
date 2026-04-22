from models.database import get_db

def search_stocks(keyword):
    conn = get_db()
    c = conn.cursor()
    c.execute('''SELECT ts_code, symbol, name FROM stock_basic 
                 WHERE ts_code LIKE ? OR symbol LIKE ? OR name LIKE ? 
                 LIMIT 20''',
              (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
    rows = c.fetchall()
    conn.close()
    return [{'ts_code': r['ts_code'], 'symbol': r['symbol'], 'name': r['name']} for r in rows]

def get_kline_data(ts_code, start_date=None, end_date=None):
    """
    获取股票K线数据
    - 若指定 start_date / end_date，则按范围查询
    - 若都不指定，默认返回最近 100 个交易日数据
    """
    conn = get_db()
    c = conn.cursor()

    if start_date is None and end_date is None:
        # 默认取最近 100 条
        c.execute('''SELECT trade_date, open, close, low, high, vol 
                     FROM daily WHERE ts_code=? 
                     ORDER BY trade_date DESC LIMIT 100''', (ts_code,))
        rows = c.fetchall()
        rows.reverse()  # 转为升序
    else:
        # 按日期范围查询
        sql = "SELECT trade_date, open, close, low, high, vol FROM daily WHERE ts_code=? "
        params = [ts_code]
        if start_date:
            sql += " AND trade_date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND trade_date <= ?"
            params.append(end_date)
        sql += " ORDER BY trade_date"
        c.execute(sql, params)
        rows = c.fetchall()

    conn.close()

    if not rows:
        return {'error': f'本地数据库无 {ts_code} 的日线数据'}

    dates = [r['trade_date'] for r in rows]
    closes = [r['close'] for r in rows]
    klines = [[r['open'], r['close'], r['low'], r['high']] for r in rows]

    ma5 = [None]*4 + [sum(closes[i-4:i+1])/5 for i in range(4, len(closes))]
    ma10 = [None]*9 + [sum(closes[i-9:i+1])/10 for i in range(9, len(closes))]

    return {
        'ts_code': ts_code,
        'dates': dates,
        'klines': klines,
        'ma5': ma5,
        'ma10': ma10
    }