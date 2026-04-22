import tushare as ts
from config import TUSHARE_TOKEN, TUSHARE_PROXY_URL

ts.set_token(TUSHARE_TOKEN)
pro = ts.pro_api()
if TUSHARE_PROXY_URL:
    pro._DataApi__http_url = TUSHARE_PROXY_URL

def fetch_stock_basic():
    """获取全量股票基本信息"""
    return pro.stock_basic(exchange='', list_status='L',
                           fields='ts_code,symbol,name,area,industry,cnspell,market,list_date,act_name,act_ent_type')

def fetch_daily(ts_code, start_date, end_date):
    """获取日线行情"""
    return pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

def fetch_daily_basic(ts_code, start_date, end_date):
    """获取每日指标（包含总市值）"""
    return pro.daily_basic(ts_code=ts_code, start_date=start_date, end_date=end_date)

def fetch_adj_factor(ts_code, start_date, end_date):
    """获取复权因子"""
    return pro.adj_factor(ts_code=ts_code, start_date=start_date, end_date=end_date)

def fetch_trade_cal(start_date, end_date):
    """获取交易日历"""
    return pro.trade_cal(exchange='SSE', start_date=start_date, end_date=end_date)