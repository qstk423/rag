import streamlit as st
# 核心：必须放在所有Streamlit操作的第一行，标题永久生效
st.set_page_config(page_title="凯尔希穿搭诊断工作台", page_icon="K", layout="wide")

from auth import login, register
from styles import THEMES, get_custom_css

if "ui_theme" not in st.session_state:
    st.session_state["ui_theme"] = "罗德岛夜班"

st.markdown(get_custom_css(st.session_state["ui_theme"]), unsafe_allow_html=True)

# ====== 登录门禁 ======
if "username" not in st.session_state:
    _, auth_theme_col = st.columns([7.8, 2.2])
    with auth_theme_col:
        st.selectbox(
            "登录页主题",
            options=list(THEMES),
            key="ui_theme",
            label_visibility="collapsed",
            help="切换夜班与晨雾主题。",
        )

    st.markdown('<div class="auth-shell">', unsafe_allow_html=True)
    brand_col, form_col = st.columns([1.12, 0.88], gap="large")
    with brand_col:
        st.markdown(
            """
            <section class="auth-brand">
              <div class="auth-brand-lockup">
                <div class="auth-brand-mark" aria-hidden="true">K</div>
                <div>
                  <div class="auth-brand-name">凯尔希穿搭诊断工作台</div>
                  <div class="auth-brand-note">Rhodes Clinical Styling Desk</div>
                </div>
              </div>
              <div class="auth-statement">
                <h1>先看清现状，再给出恰当方案。</h1>
                <p>从照片中的单品、配色与版型出发，结合你的场景和偏好，得到一套能够解释、调整并收藏的穿搭建议。</p>
              </div>
              <div class="auth-capabilities">
                <div class="auth-capability"><strong>照片诊断</strong>识别后由你确认，不把模型判断直接当成事实。</div>
                <div class="auth-capability"><strong>个性建议</strong>结合场景、天气与历史反馈逐步理解偏好。</div>
                <div class="auth-capability"><strong>隐私边界</strong>原始穿搭照片仅用于当前会话分析。</div>
              </div>
            </section>
            """,
            unsafe_allow_html=True,
        )

    with form_col:
        st.markdown(
            '<div class="auth-panel"><h2 class="auth-panel-heading">进入诊断工作台</h2>'
            '<p class="auth-panel-copy">登录后继续你的穿搭咨询，第一次使用可直接创建账户。</p></div>',
            unsafe_allow_html=True,
        )
        tab_login, tab_register = st.tabs(["登录", "创建账户"])

        with tab_login:
            with st.form("login_form"):
                login_user = st.text_input(
                    "用户名",
                    placeholder="输入用户名",
                    max_chars=64,
                    autocomplete="username",
                )
                login_password = st.text_input(
                    "密码",
                    type="password",
                    placeholder="输入密码",
                    max_chars=128,
                    autocomplete="current-password",
                )
                if st.form_submit_button("进入工作台", use_container_width=True, type="primary"):
                    if not login_user.strip() or not login_password:
                        st.error("请输入用户名和密码后再进入工作台。")
                    else:
                        try:
                            ok, msg = login(login_user, login_password)
                        except (OSError, PermissionError, ValueError):
                            st.error("账户数据暂时无法读取，请稍后重试。你的输入仍保留在当前页面。")
                        else:
                            if ok:
                                st.session_state["username"] = login_user.strip()
                                st.rerun()
                            else:
                                st.error(msg)

        with tab_register:
            with st.form("register_form"):
                register_user = st.text_input(
                    "设置用户名",
                    placeholder="2–64 个字符，不使用路径符号",
                    max_chars=64,
                    autocomplete="username",
                )
                register_password = st.text_input(
                    "设置密码",
                    type="password",
                    placeholder="至少 8 个字符",
                    max_chars=128,
                    autocomplete="new-password",
                )
                if st.form_submit_button("创建账户", use_container_width=True, type="primary"):
                    if not register_user.strip() or not register_password:
                        st.error("请填写用户名和密码后再创建账户。")
                    else:
                        try:
                            ok, msg = register(register_user, register_password)
                        except (OSError, PermissionError, ValueError):
                            st.error("账户暂时无法创建，请检查目录权限后重试。")
                        else:
                            if ok:
                                st.success("账户已创建。切换到“登录”即可进入工作台。")
                            else:
                                st.error(msg)

        st.markdown(
            '<div class="auth-trust"><span class="material-symbols-rounded" aria-hidden="true">shield_lock</span>'
            '<span>密码仅保存为加盐哈希；系统不会保存可读取的明文密码。</span></div>'
            '<div class="auth-footer">灵眸 AI · 多模态穿搭顾问</div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

SESSION_ID = st.session_state["username"]

import html
import re
from urllib.parse import quote_plus
from uuid import uuid4
import config_data as config
from rag import RagService
from response_parser import parse_response
from image_utils import ImageValidationError, process_uploaded_image
from vision_schemas import FashionVisionAnalysis
from vision_service import VisionAnalysisError, VisionService


# ====== 提取选项的函数 ======
def extract_options(text):
    pattern = r"选项[123][：:]\s*(.*?)(?=选项[123][：:]|$)"
    options = re.findall(pattern, text, re.DOTALL)
    return [opt.strip() for opt in options if opt.strip()]


# ====== 渲染淘宝推荐卡片 ======
def render_taobao_card(items: list[str]) -> str:
    """生成淘宝搜索推荐卡片的 HTML"""
    if not items:
        return ""

    item_html = ""
    for item in items:
        safe_item = html.escape(item)
        url = f"https://s.taobao.com/search?q={quote_plus(item)}"
        item_html += f"""
        <a href="{url}" target="_blank" rel="noopener noreferrer" class="tab-item-link">
            <span class="material-symbols-rounded tab-item-icon" aria-hidden="true">checkroom</span>
            <span class="tab-item-name">{safe_item}</span>
            <span class="material-symbols-rounded tab-item-arrow" aria-hidden="true">open_in_new</span>
        </a>"""

    return f"""
    <div class="taobao-card">
        <div class="taobao-card-header">
            <span>方案单品</span>
            <span class="taobao-subtitle">打开淘宝搜索结果</span>
        </div>
        <div class="taobao-items">{item_html}</div>
        <div class="taobao-footer">链接为关键词搜索结果，请以商品页面信息为准。</div>
    </div>"""

has_completed_plan = any(
    message.get("taobao_items")
    for message in st.session_state.get("message", [])
)
active_step = (
    3
    if has_completed_plan
    else 2
    if st.session_state.get("vision_confirmed_hash")
    else 1
)


def _step_class(step_number: int) -> str:
    if step_number == active_step:
        return "step-item is-current"
    if step_number < active_step:
        return "step-item is-complete"
    return "step-item"


def render_system_error(title: str, guidance: str, exc: Exception | None = None) -> None:
    """Render a recoverable, user-facing error without exposing a raw traceback."""
    error_id = uuid4().hex[:8].upper()
    st.markdown(
        f'<div class="system-error"><strong>{html.escape(title)}</strong>'
        f'<span>{html.escape(guidance)} · 错误编号 {error_id}</span></div>',
        unsafe_allow_html=True,
    )
    if exc is not None:
        with st.expander("查看诊断信息", expanded=False):
            st.code(f"{type(exc).__name__}: {str(exc)[:500]}", language=None)


def render_knowledge_manager() -> None:
    """Render knowledge-base maintenance inline to avoid fragile page routing."""
    st.markdown(
        '<section class="kb-manager"><h2 class="kb-manager-heading">知识库管理</h2>'
        '<p class="kb-manager-copy">上传 UTF-8 编码的 TXT 文档。系统会检查重复内容，并在成功后加入穿搭知识检索。</p></section>',
        unsafe_allow_html=True,
    )
    close_col, _ = st.columns([1.8, 8.2])
    with close_col:
        if st.button("关闭管理面板", key="close_kb_manager", use_container_width=True):
            st.session_state["show_kb_manager"] = False
            st.rerun()

    uploaded_document = st.file_uploader(
        "选择知识文档",
        type=["txt"],
        accept_multiple_files=False,
        key="kb_upload",
        help="仅支持 UTF-8 编码的 TXT 文档，单个文件不超过 10MB。",
    )
    if uploaded_document is None:
        st.caption("没有选择文件。现有知识库不会发生变化。")
        return

    raw_document = uploaded_document.getvalue()
    if len(raw_document) > 10 * 1024 * 1024:
        st.error("文档超过 10MB。请拆分为较小的 TXT 文件后重试。")
        return
    if not raw_document:
        st.error("文档内容为空，请选择包含文字的 TXT 文件。")
        return
    try:
        document_text = raw_document.decode("utf-8-sig")
    except UnicodeDecodeError:
        st.error("无法读取文档编码。请将文件另存为 UTF-8 格式后重试。")
        return
    if not document_text.strip():
        st.error("文档中没有可用文字，请检查内容后重试。")
        return

    st.caption(
        f"已选择 {uploaded_document.name} · {len(raw_document) / 1024:.1f} KB"
    )
    if st.button(
        "确认加入知识库",
        key="confirm_kb_upload",
        type="primary",
        use_container_width=True,
    ):
        try:
            from knowledge_base import KnowledgeBaseService

            if "knowledge_service" not in st.session_state:
                st.session_state["knowledge_service"] = KnowledgeBaseService()
            with st.spinner("正在解析并写入知识库…"):
                result = st.session_state["knowledge_service"].upload_by_str(
                    document_text, uploaded_document.name
                )
        except Exception as exc:
            render_system_error(
                "知识文档暂时无法写入",
                "请检查网络、模型密钥和数据库写入权限后重试",
                exc,
            )
        else:
            if "跳过" in result:
                st.info("这份内容已经存在，系统没有重复写入。")
            else:
                st.success("文档已加入知识库，可以在后续咨询中使用。")

# ========== 应用自定义样式 ==========
st.markdown("""
<header class="app-shell-header">
  <div class="brand-cluster">
    <div class="brand-mark" aria-hidden="true">K</div>
    <div class="brand-copy">
      <h1 class="brand-title">凯尔希穿搭诊断工作台</h1>
      <div class="brand-subtitle">把照片证据、场景需求与个人偏好放在同一张工作台上</div>
    </div>
  </div>
  <div class="header-status"><span class="status-dot"></span>顾问系统在线</div>
</header>
""", unsafe_allow_html=True)
st.markdown(
    f"""
<nav class="step-strip" aria-label="穿搭诊断步骤">
  <div class="{_step_class(1)}"><span class="step-number">1</span><span>上传或描述现状</span></div>
  <div class="{_step_class(2)}"><span class="step-number">2</span><span>确认识别结果</span></div>
  <div class="{_step_class(3)}"><span class="step-number">3</span><span>获取并调整方案</span></div>
</nav>
""",
    unsafe_allow_html=True,
)

# ====== 浏览器定位（独立组件） ======
st.components.v1.html(
    """<script>
(function(){
var d=sessionStorage.getItem('geo_done'),a=sessionStorage.getItem('geo_lat'),b=sessionStorage.getItem('geo_lon');
if(a&&b){var s='?lat='+a+'&lon='+b;if(window.location.search!==s)window.location.search=s;}
else if(!d&&navigator.geolocation){navigator.geolocation.getCurrentPosition(function(p){
var x=p.coords.latitude.toFixed(4),y=p.coords.longitude.toFixed(4);
sessionStorage.setItem('geo_lat',x);sessionStorage.setItem('geo_lon',y);sessionStorage.setItem('geo_done','1');
window.location.search='?lat='+x+'&lon='+y;
},function(){sessionStorage.setItem('geo_done','1');},{timeout:5000});
}})();
</script>""", height=0,
)


# ====== 读取定位 + 获取天气 ======
if "weather_info" not in st.session_state:
    lat_str = st.query_params.get("lat")
    lon_str = st.query_params.get("lon")
    weather_text = ""
    if lat_str and lon_str:
        try:
            from weather import get_weather_info
            weather_text = get_weather_info(float(lat_str), float(lon_str))
        except (TypeError, ValueError, RuntimeError, OSError):
            weather_text = ""
    st.session_state["weather_info"] = weather_text

# ====== 工作台工具栏 ======
theme_col, weather_col, action_col = st.columns([2.2, 5.8, 1.8])
with theme_col:
    st.selectbox(
        "界面主题",
        options=list(THEMES),
        key="ui_theme",
        label_visibility="collapsed",
        help="深色与浅色主题都保留凯尔希的药剂绿识别色。",
    )
with weather_col:
    weather_display = st.session_state.get("weather_info", "")
    if weather_display:
        safe_weather_display = html.escape(str(weather_display))
        st.markdown(
            f'<div class="workspace-copy" style="padding-top:0.65rem;">当前环境 · {safe_weather_display}</div>',
            unsafe_allow_html=True,
        )
with action_col:
    with st.popover("会话设置", use_container_width=True):
        if st.button("打开知识库管理", use_container_width=True, key="kb_btn"):
            st.session_state["show_kb_manager"] = True
        st.caption("清除操作会同时移除当前页面中的对话和效果图记录。")
        if st.button("清除当前会话", use_container_width=True, key="clear_chat_btn"):
            try:
                from file_history_store import get_history
                get_history(SESSION_ID).clear()
            except (OSError, PermissionError, ValueError) as exc:
                render_system_error(
                    "当前会话未能清除",
                    "对话仍然保留，请检查数据目录权限后重试",
                    exc,
                )
            else:
                st.session_state["message"] = [
                    {"role": "assistant", "content": "博士，先上传照片，或直接告诉我今天的场景与需求。"}
                ]
                st.session_state["option_keys"] = set()
                st.session_state["image_history"] = []
                st.rerun()

if st.session_state.get("show_kb_manager"):
    render_knowledge_manager()


# ========== 初始化对话历史 (带出场动画) ==========
if "message" not in st.session_state:
    st.session_state["message"] = [
        {"role": "assistant", "content": "博士，先上传照片，或直接告诉我今天的场景与需求。"}
    ]
    st.session_state["option_keys"] = set()
    st.session_state["clicked_option"] = None
    st.session_state["user_traits"] = "未指定"

# 初始化RAG服务
if "rag" not in st.session_state:
    try:
        st.session_state["rag"] = RagService()
    except Exception as exc:
        render_system_error(
            "智能顾问暂时未能启动",
            "请检查模型密钥、网络连接和 Chroma 数据库写入权限，然后刷新页面",
            exc,
        )
        if st.button("重新尝试启动", key="retry_rag_start", type="primary"):
            st.rerun()
        st.stop()

# 初始化图片生成服务 + 历史
if "image_gen" not in st.session_state:
    try:
        from image_gen import ImageGenService
        st.session_state["image_gen"] = ImageGenService()
    except Exception:
        st.session_state["image_gen"] = None
        st.session_state["image_gen_unavailable"] = True
if "image_history" not in st.session_state:
    st.session_state["image_history"] = []

if "vision_uploader_nonce" not in st.session_state:
    st.session_state["vision_uploader_nonce"] = 0


def _split_user_list(text: str) -> list[str]:
    normalized = re.sub(r"[，、；;\n]", ",", text or "")
    result = []
    for value in normalized.split(","):
        item = value.strip()
        if item and item not in result:
            result.append(item)
    return result


def _clear_vision_state() -> None:
    for key in [
        "vision_source_hash",
        "vision_analysis",
        "vision_confirmed_analysis",
        "vision_context",
        "vision_confirmed_hash",
    ]:
        st.session_state.pop(key, None)
    st.session_state["vision_uploader_nonce"] += 1


def render_vision_panel() -> None:
    """渲染图片上传、识别、人工修正和应用界面。"""
    st.markdown('<h2 class="workspace-heading">照片诊断</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="workspace-copy">上传当前穿搭，确认模型看到的单品，再把结果带入咨询。</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="trust-note"><span class="material-symbols-rounded trust-symbol" aria-hidden="true">verified_user</span>'
        '<span>原图仅用于当前会话分析，不写入长期用户记忆。</span></div>',
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "选择穿搭照片",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"vision_upload_{st.session_state['vision_uploader_nonce']}",
        accept_multiple_files=False,
        help="支持 JPG、PNG 和 WebP。建议使用光线清晰、全身或半身可见的照片。",
    )

    if uploaded is None:
        if st.session_state.get("vision_context"):
            st.markdown(
                '<div class="analysis-summary"><strong>图片分析已启用</strong><br>'
                '<span>后续咨询会继续结合已确认的服饰属性。</span></div>',
                unsafe_allow_html=True,
            )
            if st.button("移除图片分析", key="clear_saved_vision", width="stretch"):
                _clear_vision_state()
                st.rerun()
        else:
            st.caption("暂时不上传也可以，右侧可以直接进行文字咨询。")
            st.markdown(
                '<a class="consult-jump" href="#consultation-workspace">'
                '<span class="material-symbols-rounded" aria-hidden="true">chat</span>'
                '先进行文字咨询</a>',
                unsafe_allow_html=True,
            )
        return

    try:
        processed = process_uploaded_image(
            uploaded.getvalue(),
            max_upload_bytes=config.vision_max_upload_mb * 1024 * 1024,
            max_dimension=config.vision_max_dimension,
        )
    except ImageValidationError as exc:
        st.error(str(exc))
        return

    if st.session_state.get("vision_source_hash") != processed.sha256:
        for key in [
            "vision_analysis", "vision_confirmed_analysis", "vision_context",
            "vision_confirmed_hash",
        ]:
            st.session_state.pop(key, None)
        st.session_state["vision_source_hash"] = processed.sha256

    st.image(
        processed.data,
        caption=f"图片已校验 · {processed.width}×{processed.height}",
        width="stretch",
    )
    analysis_data = st.session_state.get("vision_analysis")
    analyze_label = "重新识别" if analysis_data else "开始识别穿搭"
    action_col, clear_col = st.columns(2)
    with action_col:
        analyze_clicked = st.button(
            analyze_label,
            key=f"analyze_{processed.sha256}",
            width="stretch",
            type="primary",
        )
    with clear_col:
        if st.button("更换照片", key=f"clear_{processed.sha256}", width="stretch"):
            _clear_vision_state()
            st.rerun()

    if analyze_clicked:
        try:
            if "vision_service" not in st.session_state:
                st.session_state["vision_service"] = VisionService()
            with st.spinner("正在识别单品、颜色与版型…"):
                analysis = st.session_state["vision_service"].analyze(processed)
            st.session_state["vision_analysis"] = analysis.model_dump()
            analysis_data = st.session_state["vision_analysis"]
        except VisionAnalysisError as exc:
            render_system_error(
                "这张照片暂时未能识别",
                "请确认模型服务可用，或更换一张光线清晰的照片后重试",
                exc,
            )
            return
        except Exception as exc:
            render_system_error(
                "图片分析服务暂时不可用",
                "请检查网络和视觉模型配置后重试，当前照片不会丢失",
                exc,
            )
            return

    if not analysis_data:
        st.caption("识别后会生成可修正的单品属性，不会直接把模型判断当成事实。")
        return

    analysis = FashionVisionAnalysis.model_validate(analysis_data)
    garment_names = "、".join(
        garment.category for garment in analysis.garments if garment.category
    ) or "暂未识别到明确单品"
    style_summary = "、".join(analysis.overall_style) or "待确认"
    st.markdown(
        f'<div class="analysis-summary"><strong>识别摘要</strong><br>'
        f'<span>{html.escape(garment_names)} · {html.escape(style_summary)}</span></div>',
        unsafe_allow_html=True,
    )

    with st.expander("检查并修正识别结果", expanded=False):
        st.caption("光线、遮挡和镜面反射可能影响判断。只需修改明显错误的项目。")
        garment_rows = [garment.model_dump() for garment in analysis.garments]
        edited_rows = st.data_editor(
            garment_rows,
            column_order=["category", "color", "pattern", "fit", "material", "confidence"],
            column_config={
                "category": "单品类别", "color": "颜色", "pattern": "图案",
                "fit": "版型", "material": "材质", "confidence": "置信度",
            },
            disabled=["confidence"],
            num_rows="dynamic",
            width="stretch",
            key=f"vision_editor_{processed.sha256}",
        )
        style_text = st.text_input(
            "整体风格",
            value="，".join(analysis.overall_style),
            key=f"vision_style_{processed.sha256}",
        )
        palette_text = st.text_input(
            "主要配色",
            value="，".join(analysis.color_palette),
            key=f"vision_palette_{processed.sha256}",
        )
        strengths_text = st.text_area(
            "当前优点",
            value="\n".join(analysis.strengths),
            key=f"vision_strengths_{processed.sha256}",
        )
        issues_text = st.text_area(
            "可能问题",
            value="\n".join(analysis.possible_issues),
            key=f"vision_issues_{processed.sha256}",
        )

        if st.button(
            "确认并用于本次咨询",
            key=f"apply_vision_{processed.sha256}",
            width="stretch",
            type="primary",
        ):
            try:
                edited_payload = analysis.model_dump()
                edited_payload.update({
                    "garments": edited_rows,
                    "overall_style": _split_user_list(style_text),
                    "color_palette": _split_user_list(palette_text),
                    "strengths": _split_user_list(strengths_text),
                    "possible_issues": _split_user_list(issues_text),
                })
                edited = FashionVisionAnalysis.model_validate(edited_payload)
            except ValueError as exc:
                st.error(f"修正后的属性格式不正确：{exc}")
            else:
                st.session_state["vision_confirmed_analysis"] = edited.model_dump()
                st.session_state["vision_context"] = edited.to_context()
                st.session_state["vision_confirmed_hash"] = processed.sha256
                st.success("已确认。后续建议会结合这些服饰属性。")

    if st.session_state.get("vision_confirmed_hash") == processed.sha256:
        st.success("当前图片分析已启用")

def render_recommendation_actions(message: dict, message_index: int) -> None:
    """在方案结果中持久渲染效果图、收藏与反馈控件。"""
    items = message.get("taobao_items") or []
    if not items:
        return

    recommendation_id = message.setdefault(
        "recommendation_id", f"legacy-{message_index}"
    )
    vibe = message.get("vibe", "")
    image_url = message.get("image_url", "")

    if image_url:
        st.image(image_url, caption="本次方案效果图", use_container_width=True)

    favorite_col, feedback_col = st.columns(2)
    with favorite_col:
        if message.get("favorited"):
            st.button(
                "方案已收藏",
                key=f"fav_done_{recommendation_id}",
                use_container_width=True,
                disabled=True,
            )
        elif st.button(
            "收藏方案",
            key=f"fav_{recommendation_id}",
            use_container_width=True,
            type="primary",
        ):
            try:
                st.session_state["rag"].user_memory.add_collection(
                    SESSION_ID, message["content"], vibe, items, image_url
                )
            except (OSError, PermissionError, ValueError) as exc:
                render_system_error(
                    "方案暂时无法收藏",
                    "方案仍保留在当前对话中，请检查数据目录权限后重试",
                    exc,
                )
            else:
                message["favorited"] = True
                st.rerun()

    rating = message.get("feedback_rating")
    with feedback_col:
        if rating:
            st.button(
                f"已评价：{rating}",
                key=f"rating_done_{recommendation_id}",
                use_container_width=True,
                disabled=True,
            )
        elif st.button(
            "评价方案",
            key=f"open_feedback_{recommendation_id}",
            use_container_width=True,
        ):
            st.session_state[f"feedback_open_{recommendation_id}"] = True
            st.rerun()

    if rating:
        return

    if not st.session_state.get(f"feedback_open_{recommendation_id}"):
        return

    step_key = f"feedback_step_{recommendation_id}"
    if st.session_state.get(step_key) == "items":
        disliked = st.multiselect(
            "哪些单品不满意？",
            options=items,
            key=f"disliked_{recommendation_id}",
        )
        confirm_col, all_col = st.columns(2)
        with confirm_col:
            if st.button(
                "提交所选单品",
                key=f"confirm_{recommendation_id}",
                use_container_width=True,
                type="primary",
            ):
                selected = disliked or list(items)
                try:
                    st.session_state["rag"].user_memory.add_feedback(
                        SESSION_ID, vibe, items, "不满意", disliked_items=selected
                    )
                except (OSError, PermissionError, ValueError) as exc:
                    render_system_error(
                        "反馈暂时未能保存",
                        "你的选择仍在当前页面，请检查数据目录权限后重试",
                        exc,
                    )
                else:
                    message["feedback_rating"] = f"不满意（{len(selected)} 件）"
                    st.session_state.pop(step_key, None)
                    st.rerun()
        with all_col:
            if st.button(
                "全部不满意",
                key=f"all_bad_{recommendation_id}",
                use_container_width=True,
            ):
                try:
                    st.session_state["rag"].user_memory.add_feedback(
                        SESSION_ID, vibe, items, "不满意", disliked_items=list(items)
                    )
                except (OSError, PermissionError, ValueError) as exc:
                    render_system_error(
                        "反馈暂时未能保存",
                        "你的选择仍在当前页面，请检查数据目录权限后重试",
                        exc,
                    )
                else:
                    message["feedback_rating"] = "不满意（全部）"
                    st.session_state.pop(step_key, None)
                    st.rerun()
        return

    st.caption("这套方案与你的需求匹配吗？")
    rating_columns = st.columns(3)
    for column, option in zip(rating_columns, ["满意", "一般", "不满意"]):
        with column:
            if st.button(
                option,
                key=f"rating_{recommendation_id}_{option}",
                use_container_width=True,
            ):
                if option == "不满意":
                    st.session_state[step_key] = "items"
                else:
                    try:
                        st.session_state["rag"].user_memory.add_feedback(
                            SESSION_ID, vibe, items, option
                        )
                    except (OSError, PermissionError, ValueError) as exc:
                        render_system_error(
                            "反馈暂时未能保存",
                            "方案仍保留在当前对话中，请检查数据目录权限后重试",
                            exc,
                        )
                        return
                    else:
                        message["feedback_rating"] = option
                st.rerun()


AVATAR_MAP = {
    "user": ":material/person:",
    "assistant": ":material/medical_services:",
}


def render_message_history() -> None:
    """渲染对话、方案和可选追问。"""
    for index, message in enumerate(st.session_state["message"]):
        with st.chat_message(message["role"], avatar=AVATAR_MAP.get(message["role"])):
            st.write(message["content"])

            if (
                message["role"] == "assistant"
                and index not in st.session_state["option_keys"]
            ):
                options = extract_options(message["content"])
                if options:
                    st.session_state["option_keys"].add(index)
                    option_columns = st.columns(len(options))
                    for option_index, option in enumerate(options):
                        with option_columns[option_index]:
                            if st.button(
                                option,
                                key=f"opt_{index}_{option_index}",
                                use_container_width=True,
                            ):
                                st.session_state["clicked_option"] = option
                                st.rerun()

            if message.get("taobao_items"):
                st.markdown(
                    '<div class="section-label">当前穿搭方案</div>',
                    unsafe_allow_html=True,
                )
                render_recommendation_actions(message, index)
                st.markdown(
                    render_taobao_card(message["taobao_items"]),
                    unsafe_allow_html=True,
                )


def run_consultation(final_prompt: str) -> None:
    """执行检索、生成和图片生成，并将完整方案写回会话。"""
    vision_context = st.session_state.get("vision_context", "")
    retrieval_input = final_prompt
    if vision_context:
        retrieval_input = f"{final_prompt}\n{vision_context}"

    st.session_state["message"].append({"role": "user", "content": final_prompt})

    try:
        with st.status("正在理解你的需求…", expanded=True) as status:
            status.update(label="正在读取照片、场景与个人偏好", state="running")
            with st.spinner(""):
                _rewritten_query, docs = st.session_state["rag"].retrieve_context(
                    retrieval_input
                )
                documents_context = st.session_state["rag"].format_documents(docs)
                context_text = documents_context
                if vision_context:
                    context_text = f"{vision_context}\n\n{documents_context}"

            status.update(label="正在结合穿搭知识与天气条件", state="running")
            if docs:
                with st.expander(f"查看本次建议依据（{len(docs)} 条）", expanded=False):
                    for doc_index, doc in enumerate(docs, 1):
                        source = str(doc.metadata.get("source", "未知来源"))
                        raw_preview = (
                            doc.page_content[:120] + "…"
                            if len(doc.page_content) > 120
                            else doc.page_content
                        )
                        st.markdown(f"**参考 {doc_index} · {source}**")
                        st.caption(raw_preview)

            status.update(label="正在生成可执行的穿搭方案", state="running")
            response_stream = st.session_state["rag"].get_stream_chain(
                use_external_context=True
            ).stream(
                {
                    "input": final_prompt,
                    "context": context_text,
                    "user_memory": st.session_state["rag"].get_formatted_memory(
                        SESSION_ID
                    ),
                    "weather_info": st.session_state.get("weather_info", ""),
                },
                {"configurable": {"session_id": SESSION_ID}},
            )
            full_response = "".join(response_stream)
            if not full_response.strip():
                raise RuntimeError("模型返回了空响应")
            status.update(label="穿搭方案已完成", state="complete")

        parsed = parse_response(full_response)
        if parsed.traits:
            st.session_state["user_traits"] = parsed.traits

        st.session_state["rag"].update_memory(SESSION_ID, final_prompt, full_response)
    except Exception as exc:
        render_system_error(
            "这次穿搭方案没有生成完成",
            "你的问题已经保留，请检查网络或模型额度后再次发送",
            exc,
        )
        st.session_state["failed_prompt"] = final_prompt
        return

    image_url = ""
    if parsed.items and st.session_state.get("image_gen") is not None:
        try:
            generation_prompt = st.session_state["image_gen"].build_prompt(
                parsed.items,
                parsed.vibe,
                st.session_state.get("user_traits", ""),
            )
            with st.spinner("正在生成方案效果图…"):
                image_url, error_msg = st.session_state["image_gen"].generate(
                    generation_prompt
                )
            if image_url:
                st.session_state["image_history"].append(
                    {"url": image_url, "items": parsed.items}
                )
            elif error_msg:
                st.warning(f"效果图暂时生成失败：{error_msg}。你仍可查看文字方案与单品。")
        except Exception as exc:
            render_system_error(
                "效果图暂时无法生成",
                "文字方案已经保留，你可以继续查看单品或稍后再试",
                exc,
            )
    elif parsed.items and st.session_state.get("image_gen_unavailable"):
        st.warning("效果图服务暂时不可用，但文字方案和单品推荐不受影响。")

    st.session_state["message"].append(
        {
            "role": "assistant",
            "content": parsed.text or full_response,
            "taobao_items": parsed.items or None,
            "vibe": parsed.vibe,
            "traits": parsed.traits,
            "image_url": image_url,
            "recommendation_id": uuid4().hex,
        }
    )
    st.rerun()


def render_saved_outfits() -> None:
    """将历史效果图和收藏收进同一个低干扰抽屉。"""
    try:
        from user_memory import UserMemoryStore
        collections = UserMemoryStore().get_collections(SESSION_ID)
    except (OSError, PermissionError, ValueError) as exc:
        render_system_error(
            "收藏暂时无法读取",
            "当前咨询仍可继续，请检查用户数据目录权限后重试",
            exc,
        )
        collections = []
    image_history = st.session_state.get("image_history", [])
    if not image_history and not collections:
        return

    with st.expander("最近方案与收藏", expanded=False):
        recent_tab, collection_tab = st.tabs(["最近效果图", "我的收藏"])
        with recent_tab:
            if not image_history:
                st.caption("本次会话还没有生成效果图。")
            else:
                columns = st.columns(2)
                for index, image_record in enumerate(reversed(image_history)):
                    with columns[index % 2]:
                        st.image(
                            image_record["url"],
                            caption=" · ".join(image_record["items"]),
                            use_container_width=True,
                        )
        with collection_tab:
            if not collections:
                st.caption("还没有收藏方案。")
            else:
                columns = st.columns(2)
                for index, collection in enumerate(reversed(collections)):
                    with columns[index % 2]:
                        if collection.get("image_url"):
                            st.image(
                                collection["image_url"],
                                use_container_width=True,
                            )
                        vibe_text = collection.get("vibe", "")
                        items_text = " · ".join(collection.get("items", []))
                        st.caption(
                            f"{vibe_text} · {items_text}"
                            if vibe_text
                            else items_text
                        )


def render_consultation_workspace() -> None:
    """渲染右侧咨询与方案工作区。"""
    st.markdown(
        '<h2 id="consultation-workspace" class="workspace-heading">穿搭方案</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="workspace-copy">告诉凯尔希场景、天气、预算或你最想改善的部分。</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="quick-prompts">不知道怎么开始？选择一个常用场景：</div>',
        unsafe_allow_html=True,
    )
    prompt_columns = st.columns(3)
    quick_prompts = [
        ("通勤搭配", "结合我的照片，给我一套适合日常通勤的穿搭方案"),
        ("约会优化", "结合我的照片，帮我优化一套自然、有精神的约会穿搭"),
        ("旅行轻装", "结合我的照片，推荐一套舒适、方便活动的旅行穿搭"),
    ]
    for column, (label, value) in zip(prompt_columns, quick_prompts):
        with column:
            if st.button(label, key=f"quick_{label}", use_container_width=True):
                st.session_state["clicked_option"] = value
                st.rerun()

    render_message_history()

    clicked_prompt = st.session_state.pop("clicked_option", None)
    chat_prompt = st.chat_input(
        "描述场景、预算或想改善的问题…",
        key="chat_input_main",
    )
    final_prompt = clicked_prompt or chat_prompt
    if final_prompt:
        run_consultation(final_prompt)

    render_saved_outfits()


left_panel, right_panel = st.columns([0.36, 0.64], gap="large")
with left_panel:
    render_vision_panel()
with right_panel:
    render_consultation_workspace()
