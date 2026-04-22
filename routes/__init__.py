from flask import Blueprint

stock_bp = Blueprint('stock', __name__, url_prefix='/api')
board_bp = Blueprint('board', __name__, url_prefix='/api')
logs_bp = Blueprint('logs', __name__, url_prefix='/api')  # 新增

from . import stock_routes, board_routes, logs_routes