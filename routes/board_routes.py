from flask import request, jsonify
from . import board_bp
from models.board import (
    get_all_boards, create_board, delete_board,
    get_board_stocks, add_stock_to_board, remove_stock_from_board
)
from models.index_calc import calc_board_index, get_board_index_kline

@board_bp.route('/boards', methods=['GET', 'POST', 'DELETE'])
def manage_boards():
    if request.method == 'GET':
        boards = get_all_boards()
        return jsonify(boards)
    elif request.method == 'POST':
        data = request.json
        name = data.get('name')
        if not name:
            return jsonify({'error': '板块名称不能为空'}), 400
        board = create_board(name)
        if board:
            return jsonify(board)
        else:
            return jsonify({'error': '板块名称已存在'}), 400
    elif request.method == 'DELETE':
        board_id = request.args.get('id')
        if not board_id:
            return jsonify({'error': '缺少板块id'}), 400
        delete_board(board_id)
        return jsonify({'success': True})

@board_bp.route('/board/<int:board_id>/stocks', methods=['GET', 'POST', 'DELETE'])
def board_stocks(board_id):
    if request.method == 'GET':
        stocks = get_board_stocks(board_id)
        return jsonify(stocks)
    elif request.method == 'POST':
        data = request.json
        ts_code = data.get('ts_code')
        if not ts_code:
            return jsonify({'error': '缺少股票代码'}), 400
        success = add_stock_to_board(board_id, ts_code)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'error': '股票已在板块中'}), 400
    elif request.method == 'DELETE':
        ts_code = request.args.get('ts_code')
        if not ts_code:
            return jsonify({'error': '缺少股票代码'}), 400
        remove_stock_from_board(board_id, ts_code)
        return jsonify({'success': True})

@board_bp.route('/board/<int:board_id>/index', methods=['GET', 'POST'])
def board_index(board_id):
    """
    GET: 获取板块指数的 OHLC K线数据（聚合成分股价格）
        支持可选参数 start_date, end_date (YYYYMMDD)
    POST: 重新计算板块指数点位（用于基期设置）
         请求体可包含 {"base_date": "YYYYMMDD"}
    """
    if request.method == 'POST':
        data = request.json or {}
        base_date = data.get('base_date')
        success, message = calc_board_index(board_id, force_base_date=base_date)
        if success:
            return jsonify({'success': True, 'message': message})
        else:
            return jsonify({'success': False, 'error': message}), 400

    # GET 请求
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    data = get_board_index_kline(board_id, start_date, end_date)
    if 'message' in data:
        return jsonify(data), 404
    return jsonify(data)