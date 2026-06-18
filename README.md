# AI伴侣升级 - 模块化版本

## 📁 项目结构

```
Ai伴侣升级/
├── main.py              # 主入口（UI层）
├── config.py            # 配置管理
├── session_manager.py   # 会话管理器
├── api_client.py        # API 客户端
├── prompt.py            # Prompt 模板
├── utils.py             # 工具函数
├── .env                 # 环境变量配置
├── resource/            # 资源文件目录
│   └── logo.png         # Logo 图片
└── session/             # 会话数据目录（自动创建）
    └── *.json           # 会话文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install streamlit openai python-dotenv
```

### 2. 配置 API Key

编辑 `.env` 文件，填入你的 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=your_actual_api_key_here
```

### 3. 准备资源文件

将你的 logo 图片放到 `resource/` 目录下，命名为 `logo.png`

### 4. 运行应用

```bash
cd "Ai伴侣升级"
streamlit run main.py
```

## ✨ 主要特性

### 1. 模块化架构
- **config.py**: 集中管理所有配置
- **session_manager.py**: 会话的增删改查
- **api_client.py**: AI API 调用封装
- **utils.py**: 通用工具函数
- **main.py**: UI 层，负责页面渲染

### 2. 完善的异常处理
- API 调用失败时显示友好提示
- 文件操作都有 try-except 保护
- 详细的日志记录

### 3. 会话管理
- 自动保存聊天记录
- 支持多会话切换
- 一键删除不需要的会话
- 会话按时间倒序排列

### 4. 用户体验优化
- 用户消息显示在右侧（👤）
- AI 消息显示在左侧（Logo）
- 流式输出，实时显示回复
- 当前会话高亮显示

## 🔧 配置说明

### 修改模型参数

编辑 `config.py`：

```python
class Config:
    MODEL = "deepseek-v4-pro"      # 模型名称
    TEMPERATURE = 1.0               # 温度参数
    REASONING_EFFORT = "high"       # 推理效率
```

### 修改日志级别

```python
class Config:
    LOG_LEVEL = "DEBUG"  # DEBUG, INFO, WARNING, ERROR
```

### 修改页面标题

```python
class Config:
    PAGE_TITLE = "我的AI助手"
    PAGE_ICON = "🤖"
```

## 📝 代码亮点

1. **类型提示**: 所有函数都有清晰的参数和返回值类型
2. **文档字符串**: 每个类和方法都有详细说明
3. **路径安全**: 使用 `pathlib.Path` 确保跨平台兼容
4. **日志完善**: 关键操作都有日志记录
5. **代码规范**: 遵循 PEP8 规范

## ⚠️ 注意事项

1. 首次运行会自动创建 `session/` 目录
2. 确保 `.env` 文件中的 API Key 正确
3. logo.png 文件必须存在于 `resource/` 目录
4. Python 版本建议 3.10+

## 🐛 常见问题

### Q: 提示 API Key 未配置
A: 检查 `.env` 文件是否存在，以及 `DEEPSEEK_API_KEY` 是否正确设置

### Q: 找不到 logo.png
A: 确保 `resource/logo.png` 文件存在，或者修改 `config.py` 中的路径

### Q: 会话没有保存
A: 检查是否有写入权限，查看控制台日志了解详细错误

## 📄 License

本项目仅供学习使用
