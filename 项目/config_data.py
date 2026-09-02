
"""
全局配置 —— 所有 API 密钥通过环境变量加载，禁止硬编码

使用方式：
  1. 复制 .env.example 为 .env
  2. 在 .env 中填入真实的 API Key
  3. .env 已加入 .gitignore，不会提交到仓库
"""
import os
from dotenv import load_dotenv

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_ROOT = os.path.abspath(os.getenv("APP_DATA_ROOT", PROJECT_ROOT))

# 自动寻找 .env：优先从项目根目录加载，再从 config_data.py 同目录加载
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# ====== 数据存储路径 ======
md5_path = os.path.join(DATA_ROOT, "md5.text")


# Chroma
collection_name = "rag"
persist_directory = os.path.join(DATA_ROOT, "chroma_db")

# 用户级本地存储
chat_history_directory = os.path.join(DATA_ROOT, "chat_history")
user_memory_directory = os.path.join(DATA_ROOT, "user_memory")


# spliter
chunk_size = 1000
chunk_overlap = 100
separators = ["\n\n", "\n", ".", "!", "?", "。", "！", "？", " ", ""]
max_split_char_number = 1000        # 文本分割的阈值

# ====== 检索器 ======
retriever_top_k = 4
retriever_score_threshold = 0.25
# 先按相似度取候选，再在应用层做阈值、质量和重复过滤。
# MMR 本身不会执行 score_threshold，容易为了凑满 k 返回无关资料。
retriever_search_type = "filtered_similarity"
retriever_fetch_k = 50
retriever_lambda_mult = 0.3
retriever_min_content_chars = 20
knowledge_min_content_chars = 20

# ====== 模型 ======
embedding_model = "text-embedding-v4"
chat_model = "qwen3-max"

# 图片语义理解（用户上传的穿搭照片）
vision_model = os.getenv("VISION_MODEL", "qwen3.7-plus")
vision_enabled = os.getenv("VISION_ENABLED", "true").lower() == "true"
vision_max_upload_mb = int(os.getenv("VISION_MAX_UPLOAD_MB", "10"))
vision_max_dimension = int(os.getenv("VISION_MAX_DIMENSION", "2048"))

# ====== DashScope（通义千问 + 通义万相）=====
# SDK 会自动读取 DASHSCOPE_API_KEY 环境变量
# 如果未设置，在这里提供 fallback（生产环境不建议）
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# ====== OpenRouter（预留，当前未使用） ======
openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
openrouter_base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

# ====== 通义万相生图 ======
image_gen_model = "wanx-v1"
image_gen_size = "1024*1024"
image_gen_enabled = True

# ====== 会话 ======
session_config = {
    "configurable": {
        "session_id": "user_001",
    }
}
