from flask import request, jsonify
from . import stock_bp
from models.stock import search_stocks, get_kline_data
from services.data_updater import update_all_daily, ensure_stock_basic

@stock_bp.route('/search_stock')
def search_stock():
    keyword = request.args.get('q', '')
    results = search_stocks(keyword)
    return jsonify(results)

@stock_bp.route('/kline')
def kline():
    ts_code = request.args.get('ts_code')
    if not ts_code:
        return jsonify({'error': '缺少 ts_code'}), 400

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    data = get_kline_data(ts_code, start_date, end_date)
    if 'error' in data:
        return jsonify(data), 404
    return jsonify(data)

@stock_bp.route('/update_all', methods=['POST'])
def update_all():
    try:
        ensure_stock_basic()
        count = update_all_daily()
        return jsonify({'success': True, 'message': f'已更新 {count} 只股票'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500