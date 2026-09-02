# 灵眸 AI 穿搭顾问 · Multimodal Fashion Advisor

基于 **Streamlit + LangChain + 通义千问（DashScope）** 的多模态穿搭问答应用。
上传穿搭照片 → 视觉模型识别服饰属性 → 人工修正 → RAG 检索穿搭知识库 → 结合天气与用户长期记忆生成个性化搭配方案 → 生成穿搭效果图 → 一键搜索同款商品。

界面采用「凯尔希穿搭诊断工作台」主题（罗德岛风格，深浅双主题），助手人设冷静专业、略带角色感。

## 核心功能

| 功能 | 说明 |
|---|---|
| 📷 穿搭照片理解 | qwen-vl 视觉模型提取单品、颜色、版型、材质、风格，支持人工修正后应用 |
| 🔍 RAG 知识检索 | Chroma 向量库 + 自建穿搭知识库（20+ 篇：色彩搭配、身材修饰、场合穿搭、洗涤养护等） |
| 🧠 用户长期记忆 | 记录用户身形特征、风格偏好、历史反馈，影响后续推荐（满意加分/不满降权） |
| 🌤️ 天气上下文 | 接入天气服务，按实时天气调整推荐 |
| 🎨 效果图生成 | 根据搭配方案生成穿搭效果图 |
| 🛒 商品搜索 | 淘宝商品入口，方案可落地 |
| ⭐ 收藏与反馈 | 收藏方案、对单品点赞点踩，形成数据闭环 |
| 🔐 用户系统 | 登录注册（bcrypt），多用户隔离对话与记忆 |
| 🎭 多样性原则 | 同类问题自动变换推荐角度，避免千篇一律 |

## 项目结构

```
rag/
├── 项目/                    # 主应用
│   ├── app_qa.py            # Streamlit 主界面（问答）
│   ├── app_file_uploader.py # 知识库文件上传
│   ├── rag.py               # RAG 主链（提示词/检索/生成）
│   ├── vision_service.py    # 视觉模型图片理解
│   ├── knowledge_base.py    # 知识库构建
│   ├── vector_stores.py     # Chroma 向量库服务
│   ├── user_memory.py       # 用户长期记忆
│   ├── weather.py           # 天气上下文
│   ├── image_gen.py         # 效果图生成
│   ├── auth.py              # 用户认证
│   ├── config_data.py       # 全局配置
│   └── data/                # 穿搭知识语料（20+ 篇 txt）
├── tests/                   # 单元测试（不调用外部 API）
├── Chain/                   # LangChain 学习笔记
├── Document Loaders/        # 文档加载器笔记
└── Vector/                  # 向量检索笔记
```

## 快速开始

```bash
# 1. 环境：Python 3.12
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 配置密钥
cp 项目/.env.example 项目/.env
# 编辑 项目/.env，填入 DASHSCOPE_API_KEY

# 3. 启动
cd 项目
streamlit run app_qa.py
```

### 可选视觉配置

```dotenv
VISION_MODEL=qwen3.7-plus
VISION_ENABLED=true
VISION_MAX_UPLOAD_MB=10
VISION_MAX_DIMENSION=2048
```

## 图片分析流程

1. 主页展开「上传穿搭照片」（JPG/PNG/WebP，单张 ≤10MB）
2. 点击「分析穿搭」，视觉模型提取服饰属性
3. 人工修正识别结果后「应用识别结果」
4. 提问，RAG 检索与回答将使用确认后的图片属性

> 原始上传图片仅保留在当前会话，不写入用户记忆或对话文件。

## 数据说明

- 向量库、对话历史、用户记忆默认保存在仓库根目录，可用 `APP_DATA_ROOT` 重定向
- `rebuild_knowledge_base.py` 可重建知识库（生成 `knowledge_rebuild_report_*.json` 报告）

## 测试

```bash
python3 -m unittest discover -s tests -v
```

测试不调用外部模型 API。

## 技术栈

Streamlit · LangChain（core/community/chroma） · DashScope（通义千问 qwen3-max + text-embedding-v4 + qwen-vl） · ChromaDB · bcrypt · Pillow · Pydantic

## 隐私

- `.env` 密钥文件不入库
- 原始图片仅存于会话内
- 用户数据（`auth_users.json`、`chat_history/`、`user_memory/`、`chroma_db/`）均已 gitignore
