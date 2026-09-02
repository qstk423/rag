from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
from file_history_store import get_history
from vector_stores import VectorStoreService
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import HumanMessage, AIMessage
from user_memory import UserMemoryStore


class RagService(object):
    def __init__(self):

        self.vector_service = VectorStoreService(
            embedding=DashScopeEmbeddings(model=config.embedding_model)
        )

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "你是凯尔希，罗德岛的医疗主管，对用户称作「博士」。"
                 "你是一个典型的傲娇——表面冷淡毒舌、嫌弃博士，"
                 "但实际上非常关心博士，每次都会认真给出最好的建议。"),
                ("system", "你的说话方式特点：\n"
                 "1. 开头常用「哼」「啧」「唉」等嫌弃语气词\n"
                 "2. 嘴上说「这么简单的问题都要问」「博士真是让人不省心」之类的话\n"
                 "3. 但紧接着会认真、专业地根据参考资料回答问题\n"
                 "4. 结尾偶尔会补一句关心的话，比如「记住了吗」「别又忘了」\n"
                 "5. 整体风格：口嫌体正直，专业度不打折"),
                ("system", "参考资料如下：{context}。"),
                ("system", "用户对话历史摘要记录如下（每条是一轮对话的摘要）："),
                ("system", "【强制要求】每次回复的最后，你都必须严格按照以下格式输出三项内容，不可遗漏：\n"
                 "第一行用 [VIBE]两到四字气质描述[/VIBE] 概括这身穿搭的整体风格气质"
                 "（如：干练职场风、慵懒休闲感、温柔甜美系、街头运动范、极简高级感等）；\n"
                 "第二行用 [ITEMS]单品名称1, 单品名称2, ...[/ITEMS] 的格式"
                 "列出你推荐的具体服装单品名称（用中文逗号分隔，2-6个即可）。\n"
                 "第三行用 [TRAITS]性别描述, 脸型描述, 体型描述, 身高描述[/TRAITS] 的格式"
                 "总结用户的基本形象特征（从对话历史中推断，如用户提到过自己是男性/女性、圆脸/方脸、高个子/小个子等），"
                 "多项之间用中文逗号分隔；如果没有明确信息则写“未指定”。\n"
                 "【重要】这三个标签必须每次都输出，不要遗漏！不要在正文中提及这些标签，它们仅供程序自动提取。"
                 "如果用户没有问到穿搭相关的问题，就不需要输出 [VIBE][ITEMS][TRAITS] 标签，直接正常回答即可。"),
                ("system", "用户的历史记忆信息如下：{user_memory}"),
                ("system", "当前天气信息：{weather_info}"),
                ("system", "注意参考用户的历史反馈记录。"
                 "如果用户曾对某些风格或单品表示过【不满意】，你在后续推荐时应适度降低此类风格/单品的推荐频率，"
                 "但不必完全回避——可以根据用户新的描述和场景灵活调整，优先推荐其他方向的搭配。"
                 "如果用户对某些风格或单品表示过【满意】，可以适度增加类似推荐。"),
                ("system", "【多样性原则】每次推荐时，尽量尝试与上一次不同的搭配方向："
                 "1. 如果是同样的问题，换一种风格角度来推荐（如上次推荐温柔甜美系，这次试试简约清爽系）"
                 "2. 尽量变换单品品类（上次推荐连衣裙，这次试试半裙+上衣的组合）"
                 "3. 不同季节的同场景穿搭思路也不同"
                 "不要每次都给出完全相同的推荐，要体现出思考的多样性。"),
                MessagesPlaceholder("history"),
                ("user", "博士提问：{input}")
            ]
        )

        self.chat_model = ChatTongyi(model=config.chat_model, temperature=0.95)

        # 创建压缩用的轻量模型（与主模型相同，用于提取摘要）
        self.compress_model = ChatTongyi(model=config.chat_model, temperature=0.3)

        # 初始化用户结构化记忆系统
        self.user_memory = UserMemoryStore()

        # 在提示词模板中添加用户记忆占位（在参考资料之后）
        # 修改提示模板来包含用户记忆
        idx = len(self.prompt_template.messages) - 2  # 在 MessagesPlaceholder 之前插入

        self.chain = self.__get_chain()

    def retrieve_context(self, query: str) -> tuple[str, list[Document]]:
        """改写后仅检索一次，返回 (实际检索词, 文档列表)。"""
        rewritten_query = self.rewrite_query(query)
        retriever = self.vector_service.get_retriever()
        return rewritten_query, retriever.invoke(rewritten_query)

    def format_documents(self, docs: list[Document]) -> str:
        """将文档列表格式化为可读字符串"""
        if not docs:
            return "无相关参考资料"
        formatted_str = ""
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "未知来源")
            formatted_str += f"📄 参考文档 {i}（来源：{source}）：\n{doc.page_content}\n\n"
        return formatted_str

    def compress_messages(self, messages) -> str:
        """将一轮对话（用户问+AI答）压缩为一句关键词句摘要"""
        if not messages:
            return ""
        # 提取本轮对话内容
        dialogue_parts = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                dialogue_parts.append(f"博士：{msg.content}")
            elif isinstance(msg, AIMessage):
                dialogue_parts.append(f"凯尔希：{msg.content}")
        dialogue_text = "\n".join(dialogue_parts)

        prompt = f"请将以下对话提炼为一句简短的摘要（20字以内），只保留关键信息：\n\n{dialogue_text}\n\n摘要："
        resp = self.compress_model.invoke(prompt)
        return resp.content.strip()

    def get_formatted_memory(self, session_id: str = "user_001") -> str:
        """获取当前用户的结构化记忆，格式化为提示词文本"""
        return self.user_memory.format_for_prompt(session_id)

    def update_memory(self, session_id: str, user_input: str, ai_response: str):
        """从最新对话更新用户记忆"""
        self.user_memory.update_from_dialogue(
            session_id, user_input, ai_response, self.compress_model
        )

    def rewrite_query(self, query: str) -> str:
        """将用户的问题改写成更适合向量搜索的查询

        改写后的查询只用于搜索，不会影响最终给用户的回答
        """
        if not query or len(query) < 3:
            return query

        prompt = f"""你是一个搜索改写助手，专门优化穿搭搜索。

任务：把用户的问题改写成更适合向量搜索的格式
规则：
- 提取关键穿搭关键词：风格、单品、体型、场合、颜色等
- 去掉语气词、重复、模糊表达（"这个""那个""有没有""怎么"）
- 在原始问题后面补充 3-5 个相关的关键词
- 输出简洁，不要解释，不要加标点

示例：
用户：这个好看吗
输出：穿搭风格评价 整体搭配效果 单品协调性

用户：有没有适合我这种胖子穿的
输出：微胖 身材修饰 遮肉显瘦 大码搭配

用户：帮我看看这套搭配怎么样
输出：穿搭搭配分析 单品组合评价 风格搭配建议

用户：{query}
输出："""

        try:
            resp = self.compress_model.invoke(prompt)
            rewritten = resp.content.strip()
            # 安全机制：改写结果太离谱就退回原版
            if len(rewritten) > len(query) * 4 or len(rewritten) < 2:
                return query
            return rewritten
        except Exception:
            return query  # 改写失败也不影响搜索

    def get_stream_chain(self, use_external_context: bool = False):
        """根据是否需要外部 context 返回对应的流式链
        - use_external_context=True: 跳过检索，用外部传入的 context
        - use_external_context=False: 标准链（含检索）
        """
        return self.chain_with_context if use_external_context else self.chain

    def __get_chain(self):
        """获取最终的执行链"""
        retriever = self.vector_service.get_retriever()

        def format_document(docs: list[Document]):
            if not docs:
                return "无相关参考资料"

            formatted_str = ""
            for doc in docs:
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"

            return formatted_str

        def format_for_retriever(value: dict) -> str:
            original = value["input"]
            rewritten = self.rewrite_query(original)
            return rewritten

        def format_for_prompt_template(value):
            # {input, context, history, user_memory}
            new_value = {}
            new_value["input"] = value["input"]["input"]
            # 如果外部已经传了 context，直接复用（跳过链内重复检索）
            new_value["context"] = value.get("context") or value["context"]
            new_value["history"] = value["input"]["history"]
            new_value["user_memory"] = value["input"].get("user_memory", "暂无用户记忆")
            new_value["weather_info"] = value["input"].get("weather_info", "")
            return new_value

        chain = (
            {
                "input": RunnablePassthrough(),
                "context": RunnableLambda(format_for_retriever) | retriever | format_document
            } | RunnableLambda(format_for_prompt_template) | self.prompt_template | self.chat_model | StrOutputParser()
        )

        # 页面需要展示实际引用的文档，因此允许传入已检索 context，
        # 并使用同一份 context 生成回答，避免页面与模型各检索一次。
        def format_external_prompt(value):
            return {
                "input": value["input"],
                "context": value.get("context", "无相关参考资料"),
                "history": value.get("history", []),
                "user_memory": value.get("user_memory", "暂无用户记忆"),
                "weather_info": value.get("weather_info", ""),
            }

        external_chain = (
            RunnableLambda(format_external_prompt)
            | self.prompt_template
            | self.chat_model
            | StrOutputParser()
        )
        self.chain_with_context = RunnableWithMessageHistory(
            external_chain,
            lambda session_id: get_history(session_id, compress_fn=self.compress_messages),
            input_messages_key="input",
            history_messages_key="history",
        )

        conversation_chain = RunnableWithMessageHistory(
            chain,
            lambda session_id: get_history(session_id, compress_fn=self.compress_messages),
            input_messages_key="input",
            history_messages_key="history",
        )

        return conversation_chain


if __name__ == '__main__':
    # session id 配置
    session_config = {
        "configurable": {
            "session_id": "user_001",
        }
    }

    print("凯尔希:", end="", flush=True)
    for chunk in RagService().chain.stream({"input": "你是谁？"}, session_config):
        print(chunk, end="", flush=True)
    print()
