from flask import Flask, render_template
from models.database import init_db, get_db
from routes import stock_bp, board_bp

app = Flask(__name__)

# 注册蓝图
app.register_blueprint(stock_bp)
app.register_blueprint(board_bp)

def enable_wal():
    """启用 SQLite WAL 模式以提升并发性能"""
    conn = get_db()
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    # 初始化数据库表
    init_db()
    # 启用 WAL 模式
    enable_wal()
    # 启动应用
    app.run(debug=True, host='127.0.0.1', port=5000)