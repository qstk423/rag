"""
基于Streamlit完成WEB网页上传服务

pip install streamlit

Streamli:当WEB页面元素发生变化,则代码重新执行一遍
"""
import time

import streamlit as st
from knowledge_base import KnowledgeBaseService
from styles import CUSTOM_CSS


# ========== 应用自定义样式 ==========
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 添加网页标题
st.markdown("""
<div style="animation: fadeInDown 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards; opacity: 0;">
    <div class="page-header">📂 知识库更新服务</div>
    <hr class="custom-divider">
</div>
""", unsafe_allow_html=True)

# file_uploader
uploader_file = st.file_uploader(
    "请上传TXT文件",
    type=['txt'],
    accept_multiple_files=False,    # False表示仅接受一个文件的上传
)

# session_state就是一个字典
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()


if uploader_file is not None:
    # 提取文件的信息
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024    # KB

    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown(f'<h3>📄 文件信息</h3>', unsafe_allow_html=True)
    st.markdown(
        f'<p><span class="info-label">文件名：</span>'
        f'<span class="info-value">{file_name}</span></p>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<p><span class="info-label">格式：</span>'
        f'<span class="info-value">{file_type}</span> '
        f'<span style="margin: 0 12px; color: #c9a84c66;">|</span> '
        f'<span class="info-label">大小：</span>'
        f'<span class="info-value">{file_size:.2f} KB</span></p>',
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # get_value -> bytes -> decode('utf-8')
    text = uploader_file.getvalue().decode("utf-8")

    with st.spinner("🔄 正在载入知识库..."):       # 在spinner内的代码执行过程中，会有一个转圈动画
        time.sleep(1)
        result = st.session_state["service"].upload_by_str(text, file_name)
        st.success(f"✅ {result}")