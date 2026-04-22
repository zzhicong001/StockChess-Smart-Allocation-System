from flask import Blueprint, jsonify, request, Response
from utils.logger import get_recent_logs
import json
import time

logs_bp = Blueprint('logs', __name__, url_prefix='/api')

@logs_bp.route('/logs')
def get_logs():
    """轮询接口：返回最近日志"""
    limit = request.args.get('limit', 50, type=int)
    logs = get_recent_logs(limit)
    return jsonify(logs)

@logs_bp.route('/logs/stream')
def stream_logs():
    """SSE 实时推送接口（可选）"""
    def event_stream():
        last_len = 0
        while True:
            logs = get_recent_logs()
            if len(logs) > last_len:
                new_logs = logs[last_len:]
                last_len = len(logs)
                yield f"data: {json.dumps(new_logs)}\n\n"
            time.sleep(1)
    return Response(event_stream(), mimetype="text/event-stream")