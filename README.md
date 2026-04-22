stock_system/
├── app.py                     # Flask 应用入口
├── config.py                  # 配置文件（Tushare Token 等）
├── requirements.txt
├── data/
│   └── stocks.db              # SQLite 数据库（自动生成）
├── models/
│   ├── __init__.py
│   ├── database.py            # 数据库连接、表初始化
│   ├── stock.py               # 股票基本信息、日线数据操作
│   ├── board.py               # 板块、成分股、指数数据操作
│   └── index_calc.py          # 板块指数计算逻辑
├── services/
│   ├── __init__.py
│   ├── tushare_service.py     # Tushare 数据获取封装
│   └── data_updater.py        # 数据更新服务（全量/个股）
├── routes/
│   ├── __init__.py            # 蓝图注册
│   ├── stock_routes.py        # 股票查询、K线、数据更新 API
│   └── board_routes.py        # 板块管理、指数 API
└── templates/
    └── index.html             # 前端页面（含更新数据按钮）