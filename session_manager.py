import os
import json
import logging
from pathlib import Path
from config import Config
from utils import generate_session_id, get_logger

logger = get_logger(__name__)

class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        self.session_dir = Config.SESSION_DIR
        self._ensure_session_dir()
    
    def _ensure_session_dir(self):
        """确保会话目录存在"""
        if not self.session_dir.exists():
            self.session_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"创建会话目录: {self.session_dir}")
    
    def save_session(self, session_id: str, messages: list) -> bool:
        """
        保存会话
        
        Args:
            session_id: 会话ID
            messages: 消息列表
            
        Returns:
            是否保存成功
        """
        if not messages:
            logger.debug("消息为空，跳过保存")
            return False
        
        try:
            data = {
                "current_session": session_id,
                "messages": messages
            }
            
            file_path = self.session_dir / f"{session_id}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            
            logger.info(f"会话已保存: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"保存会话失败: {e}")
            return False
    
    def load_sessions(self) -> list:
        """
        加载所有会话列表
        
        Returns:
            会话ID列表（按时间倒序）
        """
        session_list = []
        
        if not self.session_dir.exists():
            return session_list
        
        for file_name in self.session_dir.iterdir():
            if file_name.suffix == ".json":
                session_list.append(file_name.stem)
        
        # 按时间倒序排列
        session_list.sort(reverse=True)
        logger.debug(f"加载了 {len(session_list)} 个会话")
        return session_list
    
    def load_session_data(self, session_id: str) -> dict | None:
        """
        加载指定会话的完整数据
        
        Args:
            session_id: 会话ID
            
        Returns:
            会话数据字典，不存在则返回 None
        """
        file_path = self.session_dir / f"{session_id}.json"
        
        if not file_path.exists():
            logger.warning(f"会话文件不存在: {session_id}")
            return None
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info(f"加载会话: {session_id}")
            return data
        except Exception as e:
            logger.error(f"加载会话失败: {e}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """
        删除会话
        
        Args:
            session_id: 会话ID
            
        Returns:
            是否删除成功
        """
        file_path = self.session_dir / f"{session_id}.json"
        
        if not file_path.exists():
            logger.warning(f"会话文件不存在，无法删除: {session_id}")
            return False
        
        try:
            file_path.unlink()
            logger.info(f"会话已删除: {session_id}")
            return True
        except Exception as e:
            logger.error(f"删除会话失败: {e}")
            return False
    
    @staticmethod
    def create_new_session_id() -> str:
        """创建新的会话ID"""
        return generate_session_id()

