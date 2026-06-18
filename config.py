import os
from dotenv import load_dotenv
from pathlib import Path

# 加载环境变量
load_dotenv()

# 获取项目根目录
BASE_DIR = Path(__file__).parent

class Config:
    """应用配置类"""
    # API 配置
    API_KEY = os.environ.get('DEEPSEEK_API_KEY')
    BASE_URL = "https://api.deepseek.com/v1"
    MODEL = "deepseek-chat"  # 使用正确的模型名称
    TEMPERATURE = 1.0
    REASONING_EFFORT = "high"
    
    # 路径配置
    SESSION_DIR = BASE_DIR / "session"
    RESOURCE_DIR = BASE_DIR / "resource"
    LOGO_PATH = RESOURCE_DIR / "robot.jpg"
    
    # 页面配置
    PAGE_TITLE = "AI伴侣"
    PAGE_ICON = "🫦"
    
    # 主题配色
    THEME_COLORS = {
        'primary': '#667eea',
        'secondary': '#764ba2',
        'user_message': '#ff9a9e',
        'assistant_message': '#a1c4fd',
        'background': '#f8f9fa',
        'text': '#333333'
    }
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
