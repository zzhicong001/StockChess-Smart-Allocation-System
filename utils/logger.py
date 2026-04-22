import logging
import collections
from datetime import datetime

# 日志内存队列（最多保留 200 条）
log_buffer = collections.deque(maxlen=200)

class BufferHandler(logging.Handler):
    """将日志记录存入内存队列"""
    def emit(self, record):
        msg = self.format(record)
        log_buffer.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'level': record.levelname,
            'message': msg
        })

def setup_logging():
    """配置日志同时输出到控制台和内存缓冲"""
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # 控制台处理器
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console.setFormatter(formatter)

    # 内存缓冲处理器
    buffer_handler = BufferHandler()
    buffer_handler.setLevel(logging.INFO)
    buffer_handler.setFormatter(formatter)

    logger.addHandler(console)
    logger.addHandler(buffer_handler)

def get_recent_logs(count=50):
    """获取最近 N 条日志"""
    logs = list(log_buffer)
    return logs[-count:] if len(logs) > count else logs