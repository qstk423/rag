import streamlit as st
# 核心：必须放在所有Streamlit操作的第一行，标题永久生效
st.set_page_config(page_title="罗德岛凯尔希穿衣品味鉴赏", page_icon="👑")

import time
from rag import RagService
import config_data as config

# 页面内大标题
st.title("罗德岛凯尔希穿衣品味鉴赏")
st.divider()

# 初始化对话历史
if "message" not in st.session_state:
    st.session_state["message"] = [
        {"role": "assistant", "content": "博士，有什么可以帮助你？"}
    ]

# 初始化RAG服务
if "rag" not in st.session_state:
    st.session_state["rag"] = RagService()

# 渲染历史消息
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入框
prompt = st.chat_input()

if prompt:
    # 展示用户消息
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []
    with st.spinner("凯尔希思考中..."):
        # 已修复session_id报错
        res_stream = st.session_state["rag"].chain.stream(
            {"input": prompt}, 
            {"configurable": {"session_id": "user_001"}}
        )
        
        # 流式输出捕获函数
        def capture(generator, cache_list):
            for chunk in generator:
                cache_list.append(chunk)
                yield chunk

        # 展示AI回复
        st.chat_message("assistant").write_stream(capture(res_stream, ai_res_list))
        # 保存对话历史
        st.session_state["message"].append({
            "role": "assistant", 
            "content": "".join(ai_res_list)
        })