import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'data', 'stocks.db')

# ================== Tushare 配置 ==================
# 模式选择：True = 使用预设代理及 Token，False = 使用自定义 Token
USE_PRESET_PROXY = False

# 预设配置（勿修改）
PRESET_TOKEN = 'MBFWeTlpQMbTrXMyNZTvfiAFyBGnWXkROqkeNXXLauVbLTSucjQqqHWyneTBHnKP'
PRESET_PROXY_URL = 'http://124.222.60.121:8020/'

# 自定义配置（当 USE_PRESET_PROXY = False 时生效）
CUSTOM_TOKEN = '07df32d451a70c2590a7e7276b33b3958cf2127a1fc7a7b2132e50e9'      # 请替换为您的 Tushare Pro token
CUSTOM_PROXY_URL = None              # 如需自定义代理，可填写，否则使用官方地址

# 最终生效的配置（自动根据 USE_PRESET_PROXY 选择）
if USE_PRESET_PROXY:
    TUSHARE_TOKEN = PRESET_TOKEN
    TUSHARE_PROXY_URL = PRESET_PROXY_URL
else:
    TUSHARE_TOKEN = CUSTOM_TOKEN
    TUSHARE_PROXY_URL = CUSTOM_PROXY_URL