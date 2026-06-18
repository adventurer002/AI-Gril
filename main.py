import streamlit as st
import prompt as pt
from config import Config
from utils import setup_logging, get_logger
from session_manager import SessionManager
from api_client import AIClient
from openai import APIConnectionError, APITimeoutError, AuthenticationError

# 初始化日志
setup_logging()
logger = get_logger(__name__)

# 初始化服务
session_manager = SessionManager()
api_client = AIClient()


# ==================== 页面配置 ====================
st.set_page_config(
    page_title=Config.PAGE_TITLE,
    page_icon=Config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown(f"""
<style>
    /* 主容器样式 */
    .main-header {{
        background: linear-gradient(135deg, {Config.THEME_COLORS['primary']} 0%, {Config.THEME_COLORS['secondary']} 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }}
    
    .session-info {{
        background: rgba(255,255,255,0.2);
        padding: 0.5rem 1rem;
        border-radius: 20px;
        display: inline-block;
        margin-top: 1rem;
        font-size: 0.9rem;
    }}
    
    /* 聊天消息样式 */
    .user-message {{
        background: linear-gradient(135deg, {Config.THEME_COLORS['user_message']} 0%, #fad0c4 100%);
        padding: 1rem;
        border-radius: 15px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }}
    
    .assistant-message {{
        background: linear-gradient(135deg, {Config.THEME_COLORS['assistant_message']} 0%, #c2e9fb 100%);
        padding: 1rem;
        border-radius: 15px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }}
    
    /* 输入框样式 */
    .stChatInput > div > div > input {{
        border-radius: 25px !important;
        padding: 1rem 1.5rem !important;
        border: 2px solid #e0e0e0 !important;
        transition: all 0.3s ease !important;
    }}
    
    .stChatInput > div > div > input:focus {{
        border-color: {Config.THEME_COLORS['primary']} !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }}
    
    /* 侧边栏样式 */
    .sidebar-section {{
        background: {Config.THEME_COLORS['background']};
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }}
    
    .session-button {{
        width: 100%;
        margin: 0.2rem 0;
        border-radius: 8px;
        transition: all 0.2s ease;
    }}
    
    .session-button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }}
    
    /* 按钮样式 */
    .stButton > button {{
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }}
</style>
""", unsafe_allow_html=True)


# ==================== 状态初始化 ====================
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'current_session' not in st.session_state:
    st.session_state.current_session = session_manager.create_new_session_id()


# ==================== UI 渲染 ====================
# 标题和 Logo
st.markdown("""
<div class="main-header">
    <h1 style="margin: 0; font-size: 2.5rem;">🫦 AI伴侣 - 小酒</h1>
    <div class="session-info">
        💬 当前会话: {session_id}
    </div>
</div>
""".format(session_id=st.session_state.current_session), unsafe_allow_html=True)

# 显示Logo在页面顶部居中位置
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    try:
        st.image(str(Config.LOGO_PATH), width=120)
    except:
        pass


# ==================== 侧边栏 ====================
with st.sidebar:
    st.markdown("""
    <div class="sidebar-section">
        <h3 style="color: #667eea; margin-bottom: 1rem;">⚙️ 参数设置</h3>
    """, unsafe_allow_html=True)
    
    # 创建新聊天按钮
    if st.button("✨ 创建一个新聊天", icon="➕", width="stretch", type="primary"):
        # 保存当前会话（如果有消息）
        if st.session_state.messages:
            session_manager.save_session(
                st.session_state.current_session,
                st.session_state.messages
            )
        
        # 创建新会话
        st.session_state.current_session = session_manager.create_new_session_id()
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 会话历史列表
    st.markdown("""
    <div class="sidebar-section">
        <h4 style="color: #764ba2; margin-bottom: 1rem;">📋 会话历史</h4>
    """, unsafe_allow_html=True)
    
    session_list = session_manager.load_sessions()
    
    for session_id in session_list:
        col1, col2 = st.columns([4, 1])
        
        with col1:
            # 加载会话按钮
            button_type = 'primary' if session_id == st.session_state.current_session else 'secondary'
            if st.button(
                f"💬 {session_id}",
                width="stretch",
                key=f"load_{session_id}",
                type=button_type,
                help=f"点击加载会话: {session_id}"
            ):
                session_data = session_manager.load_session_data(session_id)
                if session_data:
                    st.session_state.current_session = session_id
                    st.session_state.messages = session_data["messages"]
                    st.rerun()
        
        with col2:
            # 删除会话按钮
            if st.button(
                "🗑️",
                width="stretch",
                key=f"delete_{session_id}",
                help="删除此会话"
            ):
                deleted = session_manager.delete_session(session_id)
                if deleted:
                    # 如果删除的是当前会话，重置状态
                    if session_id == st.session_state.current_session:
                        st.session_state.current_session = session_manager.create_new_session_id()
                        st.session_state.messages = []
                    st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 添加一些提示信息
    st.markdown("""
    <div style="background: #e3f2fd; padding: 1rem; border-radius: 8px; margin-top: 1rem;">
        <p style="color: #1976d2; margin: 0; font-size: 0.9rem;">
            💡 <strong>提示：</strong>点击会话ID可加载历史聊天记录
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==================== 聊天记录显示 ====================
# 添加聊天容器样式
st.markdown("""
<div style="background: #f8f9fa; padding: 1rem; border-radius: 15px; margin: 1rem 0;">
    <h3 style="color: #667eea; text-align: center; margin-bottom: 1rem;">💬 聊天记录</h3>
</div>
""", unsafe_allow_html=True)

for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message(msg["role"], avatar="👤"):
            st.markdown(f'<div class="user-message">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        with st.chat_message(msg["role"], avatar='resource/robot.jpg'):
            st.markdown(f'<div class="assistant-message">{msg["content"]}</div>', unsafe_allow_html=True)


# ==================== 聊天输入 ====================
st.markdown("""
<div style="text-align: center; margin: 2rem 0 1rem 0;">
    <h4 style="color: #764ba2;">💭 和小酒聊天吧～</h4>
</div>
""", unsafe_allow_html=True)

prompt = st.chat_input("请和我聊天... 💕")

if prompt:
    # 显示用户消息
    with st.chat_message("user", avatar="👤"):
        st.markdown(f'<div class="user-message">{prompt}</div>', unsafe_allow_html=True)
    st.session_state.messages.append({"role": "user", "content": prompt})
    logger.info(f"用户输入: {prompt}")
    
    try:
        # 调用 API
        response = api_client.chat_stream(
            messages=st.session_state.messages,
            system_prompt=pt.ChatBot.SYSTEM_PROMPT
        )
        
        # 流式输出
        Rs_msg = st.empty()
        full_content = ""
        
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                full_content += content
                with Rs_msg.chat_message("assistant", avatar='resource/robot.jpg'):
                    st.markdown(f'<div class="assistant-message">{full_content}</div>', unsafe_allow_html=True)
        
        # 保存 AI 回复
        st.session_state.messages.append({
            "role": "assistant",
            "content": full_content
        })
        
        # 自动保存会话
        session_manager.save_session(
            st.session_state.current_session,
            st.session_state.messages
        )
        
    except AuthenticationError as e:
        logger.error(f"认证失败: {e}")
        st.error("🔑 API密钥无效，请检查 .env 文件中的 DEEPSEEK_API_KEY 配置")
        
    except APIConnectionError as e:
        logger.error(f"连接失败: {e}")
        st.error("🌐 网络连接错误，请检查：\n1. 网络连接是否正常\n2. API服务是否可用\n3. 防火墙设置")
        
    except APITimeoutError as e:
        logger.error(f"请求超时: {e}")
        st.error("⏱️ 请求超时，请稍后重试或检查网络连接")
        
    except Exception as e:
        logger.error(f"聊天失败: {e}")
        st.error(f"😔 抱歉，出现了一些问题：{str(e)}")
