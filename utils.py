import logging
from datetime import datetime
from config import Config

def setup_logging():
    """配置日志系统"""
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),
        format=Config.LOG_FORMAT
    )

def generate_session_id():
    """生成会话ID"""
    return datetime.now().strftime("%Y-%m-%d-%H:%M:%S")

def get_logger(name):
    """获取日志记录器"""
    return logging.getLogger(name)
