import logging
import time
from openai import OpenAI, APIConnectionError, APITimeoutError, AuthenticationError
from config import Config
from utils import get_logger

logger = get_logger(__name__)

class AIClient:
    """AI API 客户端"""
    
    def __init__(self):
        if not Config.API_KEY:
            raise ValueError("DEEPSEEK_API_KEY 未配置，请检查 .env 文件")
        
        self.client = OpenAI(
            api_key=Config.API_KEY,
            base_url=Config.BASE_URL,
            timeout=30.0  # 设置超时时间为30秒
        )
        logger.info("AI 客户端初始化成功")
        logger.info(f"API Base URL: {Config.BASE_URL}")
        logger.info(f"Model: {Config.MODEL}")
    
    def chat_stream(self, messages: list, system_prompt: str, max_retries: int = 3):
        """
        流式聊天
        
        Args:
            messages: 消息列表
            system_prompt: 系统提示词
            max_retries: 最大重试次数
            
        Yields:
            流式响应块
            
        Raises:
            Exception: API 调用失败时抛出异常
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    wait_time = 2 ** attempt  # 指数退避：2s, 4s, 8s
                    logger.info(f"第 {attempt + 1} 次重试，等待 {wait_time} 秒...")
                    time.sleep(wait_time)
                
                logger.debug(f"调用 API，消息数量: {len(messages)}")
                logger.debug(f"尝试次数: {attempt + 1}/{max_retries}")
                
                response = self.client.chat.completions.create(
                    model=Config.MODEL,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        *messages
                    ],
                    stream=True,
                    temperature=Config.TEMPERATURE,
                    reasoning_effort=Config.REASONING_EFFORT,
                    extra_body={"thinking": {"type": "enabled"}}
                )
                
                logger.info("API 调用成功")
                return response
                
            except AuthenticationError as e:
                logger.error(f"认证失败: API密钥可能无效 - {e}")
                raise Exception("API密钥无效，请检查 .env 文件中的 DEEPSEEK_API_KEY")
                
            except APITimeoutError as e:
                logger.warning(f"API 超时 (尝试 {attempt + 1}/{max_retries}): {e}")
                last_error = e
                continue
                
            except APIConnectionError as e:
                logger.warning(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {e}")
                last_error = e
                continue
                
            except Exception as e:
                logger.error(f"API 调用失败: {e}", exc_info=True)
                raise
        
        # 所有重试都失败
        if last_error:
            raise Exception(f"API 调用失败，已重试 {max_retries} 次。最后错误: {str(last_error)}")
