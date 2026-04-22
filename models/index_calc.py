import logging
from models.database import get_db

def calc_board_index(board_id, force_base_date=None):
    """
    计算板块价格加权指数点位（仅用于存储点位值，供后续查询）
    指数 = (当日成分股收盘价之和 / 基期收盘价之和) * 1000
    """
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT ts_code FROM board_stock WHERE board_id=?", (board_id,))
    stocks = [row['ts_code'] for row in c.fetchall()]
    if not stocks:
        logging.warning(f"板块 {board_id} 无成分股")
        conn.close()
        return False, "板块无成分股"

    placeholders = ','.join(['?'] * len(stocks))
    c.execute(f'''
        SELECT DISTINCT trade_date FROM daily 
        WHERE ts_code IN ({placeholders})
        ORDER BY trade_date
    ''', stocks)
    all_dates = [row['trade_date'] for row in c.fetchall()]
    if not all_dates:
        conn.close()
        return False, "成分股无日线数据"

    if force_base_date:
        base_date = force_base_date
        if base_date not in all_dates:
            conn.close()
            return False, f"指定基期 {base_date} 不在共同交易日范围内"
    else:
        c.execute("SELECT create_date FROM board WHERE id=?", (board_id,))
        create_date = c.fetchone()['create_date']
        base_date = all_dates[0]
        for d in all_dates:
            if d >= create_date:
                base_date = d
                break

    valid_dates = [d for d in all_dates if d >= base_date]
    if not valid_dates:
        conn.close()
        return False, f"基期 {base_date} 之后无交易日"

    # 计算基期收盘价之和
    base_sum = 0.0
    for code in stocks:
        c.execute("SELECT close FROM daily WHERE ts_code=? AND trade_date=?", (code, base_date))
        row = c.fetchone()
        if not row:
            conn.close()
            return False, f"{code} 在基期 {base_date} 无收盘价"
        base_sum += row['close']
    if base_sum == 0:
        conn.close()
        return False, "基期价格之和为零"

    c.execute("DELETE FROM board_index WHERE board_id=?", (board_id,))
    inserted = 0
    for date in valid_dates:
        daily_sum = 0.0
        valid = True
        for code in stocks:
            c.execute("SELECT close FROM daily WHERE ts_code=? AND trade_date=?", (code, date))
            row = c.fetchone()
            if row:
                daily_sum += row['close']
            else:
                valid = False
                break
        if valid:
            index_value = (daily_sum / base_sum) * 1000
            c.execute("INSERT INTO board_index (board_id, trade_date, index_value) VALUES (?,?,?)",
                      (board_id, date, index_value))
            inserted += 1

    conn.commit()
    conn.close()
    logging.info(f"板块 {board_id} 指数点位计算完成，基期 {base_date}，交易日数 {inserted}")
    return True, f"计算完成，基期 {base_date}，共 {inserted} 个交易日"

def get_board_index_kline(board_id, start_date=None, end_date=None):
    """
    获取板块指数的 OHLC K线数据（价格加权聚合）
    动态从 daily 表聚合成分股数据，生成板块级别的 open, high, low, close
    """
    conn = get_db()
    c = conn.cursor()

    # 获取成分股列表
    c.execute("SELECT ts_code FROM board_stock WHERE board_id=?", (board_id,))
    stocks = [row['ts_code'] for row in c.fetchall()]
    if not stocks:
        conn.close()
        return {'dates': [], 'klines': [], 'ma5': [], 'ma10': [], 'message': '板块无成分股'}

    # 获取所有共同交易日
    placeholders = ','.join(['?'] * len(stocks))
    query = f'''
        SELECT DISTINCT trade_date FROM daily 
        WHERE ts_code IN ({placeholders})
    '''
    params = stocks.copy()
    if start_date:
        query += " AND trade_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND trade_date <= ?"
        params.append(end_date)
    query += " ORDER BY trade_date"
    c.execute(query, params)
    dates = [row['trade_date'] for row in c.fetchall()]
    if not dates:
        conn.close()
        return {'dates': [], 'klines': [], 'ma5': [], 'ma10': [], 'message': '无交易日数据'}

    # 预先加载所有成分股在所有日期的 OHLC 数据，按日期索引
    stock_data = {}
    for code in stocks:
        c.execute('''
            SELECT trade_date, open, high, low, close 
            FROM daily 
            WHERE ts_code = ? AND trade_date IN ({})
            ORDER BY trade_date
        '''.format(','.join(['?']*len(dates))), [code] + dates)
        rows = c.fetchall()
        stock_data[code] = {row['trade_date']: row for row in rows}

    # 逐日聚合板块 OHLC
    dates_out = []
    opens = []
    highs = []
    lows = []
    closes = []

    for date in dates:
        daily_open = 0.0
        daily_high = 0.0
        daily_low = 0.0
        daily_close = 0.0
        valid = True

        for code in stocks:
            row = stock_data[code].get(date)
            if not row:
                valid = False
                break
            # 使用价格加权，权重为当日收盘价（或可采用固定权重，这里简单加总）
            # 更精确的加权应使用总股本，但此处沿用价格之和的逻辑，将 OHLC 分别加总
            daily_open += row['open']
            daily_high += row['high']
            daily_low += row['low']
            daily_close += row['close']

        if valid:
            dates_out.append(date)
            opens.append(daily_open)
            highs.append(daily_high)
            lows.append(daily_low)
            closes.append(daily_close)

    conn.close()

    if not dates_out:
        return {'dates': [], 'klines': [], 'ma5': [], 'ma10': [], 'message': '无法生成有效OHLC数据'}

    # 构建 ECharts 需要的 klines 格式: [[open, close, low, high], ...]
    klines = [[opens[i], closes[i], lows[i], highs[i]] for i in range(len(dates_out))]

    # 计算均线 (基于收盘价)
    ma5 = [None] * 4 + [sum(closes[i-4:i+1])/5 for i in range(4, len(closes))]
    ma10 = [None] * 9 + [sum(closes[i-9:i+1])/10 for i in range(9, len(closes))]

    return {
        'dates': dates_out,
        'klines': klines,
        'ma5': ma5,
        'ma10': ma10
    }