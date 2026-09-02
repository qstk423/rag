"""UI theme and component styles for the fashion consultation workspace."""

import base64
from pathlib import Path


_DISPLAY_FONT_PATH = (
    Path(__file__).resolve().parent
    / "assets"
    / "fonts"
    / "zcool-qingke-huangyou-subset.ttf"
)
_DISPLAY_FONT_DATA = base64.b64encode(_DISPLAY_FONT_PATH.read_bytes()).decode("ascii")

THEMES = {
    "罗德岛夜班": {
        "color_scheme": "dark",
        "bg": "#0d1210",
        "surface": "#141b17",
        "surface_alt": "#19221d",
        "surface_strong": "#202c25",
        "text": "#f1f5f2",
        "text_muted": "#afbeb5",
        "text_dim": "#829188",
        "accent": "#73d13d",
        "accent_hover": "#86e64a",
        "accent_soft": "#1d321f",
        "accent_ink": "#091006",
        "gold": "#c8a75d",
        "border": "#2c3a31",
        "border_strong": "#435447",
        "danger": "#ff7b72",
        "shadow": "rgba(0, 0, 0, 0.28)",
    },
    "晨雾诊室": {
        "color_scheme": "light",
        "bg": "#edf1ed",
        "surface": "#ffffff",
        "surface_alt": "#f4f7f4",
        "surface_strong": "#e5ebe6",
        "text": "#172019",
        "text_muted": "#53645a",
        "text_dim": "#6f7f75",
        "accent": "#3e8f2d",
        "accent_hover": "#317623",
        "accent_soft": "#e0efdc",
        "accent_ink": "#ffffff",
        "gold": "#8c6a25",
        "border": "#d1dbd3",
        "border_strong": "#aab9ae",
        "danger": "#b42318",
        "shadow": "rgba(38, 58, 44, 0.12)",
    },
}


def get_custom_css(theme_name: str = "罗德岛夜班") -> str:
    palette = THEMES.get(theme_name, THEMES["罗德岛夜班"])
    css = r"""
<style>
@font-face {
  font-family: "Rhodes Display";
  src: url("data:font/ttf;base64,__DISPLAY_FONT_DATA__") format("truetype");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}
:root {
  color-scheme: __COLOR_SCHEME__;
  --bg: __BG__;
  --surface: __SURFACE__;
  --surface-alt: __SURFACE_ALT__;
  --surface-strong: __SURFACE_STRONG__;
  --text: __TEXT__;
  --text-muted: __TEXT_MUTED__;
  --text-dim: __TEXT_DIM__;
  --accent: __ACCENT__;
  --accent-hover: __ACCENT_HOVER__;
  --accent-soft: __ACCENT_SOFT__;
  --accent-ink: __ACCENT_INK__;
  --gold: __GOLD__;
  --border: __BORDER__;
  --border-strong: __BORDER_STRONG__;
  --danger: __DANGER__;
  --shadow-color: __SHADOW__;
  --radius-sm: 10px;
  --radius-md: 14px;
  --radius-lg: 16px;
  --ease: cubic-bezier(0.16, 1, 0.3, 1);
  --font-ui: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC",
    "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
  --font-display: "Rhodes Display", "PingFang SC", "Microsoft YaHei", sans-serif;
}

html { scroll-behavior: smooth; }
body, .stApp, button, input, textarea, select {
  font-family: var(--font-ui) !important;
}
body { background: var(--bg); }
.stApp {
  background: var(--bg) !important;
  color: var(--text) !important;
}

/* Authentication surface */
.auth-shell {
  min-height: 72vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.auth-brand {
  min-height: 520px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: clamp(28px, 5vw, 62px);
  color: var(--text);
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}
.auth-brand-lockup {
  display: flex;
  align-items: center;
  gap: 12px;
}
.auth-brand-mark {
  width: 46px;
  height: 46px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  color: var(--accent-ink);
  background: var(--accent);
  border-radius: 12px;
  font-weight: 850;
}
.auth-brand-name {
  font-family: var(--font-display);
  font-size: 1.08rem;
  line-height: 1.2;
}
.auth-brand-note {
  color: var(--text-muted);
  font-size: 0.76rem;
  margin-top: 3px;
}
.auth-statement {
  max-width: 570px;
  margin: 54px 0 40px;
}
.auth-statement h1 {
  max-width: 12ch;
  margin: 0 0 16px !important;
  padding: 0 !important;
  font-size: clamp(2rem, 4.4vw, 4.4rem) !important;
  line-height: 1.04 !important;
  letter-spacing: -0.035em !important;
}
.auth-statement p {
  max-width: 48ch;
  margin: 0;
  color: var(--text-muted) !important;
  font-size: 0.94rem;
  line-height: 1.75;
}
.auth-capabilities {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--border);
}
.auth-capability {
  min-width: 0;
  padding: 18px 12px 0 0;
  color: var(--text-muted);
  font-size: 0.75rem;
  line-height: 1.45;
}
.auth-capability strong {
  display: block;
  margin-bottom: 5px;
  color: var(--text);
  font-size: 0.8rem;
}
.auth-capability + .auth-capability {
  padding-left: 14px;
  border-left: 1px solid var(--border);
}
.auth-panel {
  max-width: 480px;
  margin: 0 auto;
  padding: clamp(14px, 3vw, 34px) 10px;
}
.auth-panel-heading {
  margin: 0 0 6px;
  color: var(--text);
  font-size: 1.35rem;
  font-weight: 760;
  letter-spacing: -0.025em;
}
.auth-panel-copy {
  margin: 0 0 22px;
  color: var(--text-muted);
  font-size: 0.84rem;
  line-height: 1.6;
}
.auth-trust {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  margin-top: 18px;
  color: var(--text-muted);
  font-size: 0.76rem;
  line-height: 1.5;
}
.auth-trust .material-symbols-rounded { color: var(--accent); }
.auth-footer {
  margin-top: 22px;
  color: var(--text-dim);
  font-size: 0.72rem;
  text-align: center;
}
.auth-theme-row {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 10px;
}
.system-error {
  padding: 14px 16px;
  margin: 12px 0;
  color: var(--text);
  background: var(--surface-alt);
  border: 1px solid color-mix(in srgb, var(--danger) 55%, var(--border));
  border-radius: var(--radius-md);
}
.system-error strong { display: block; margin-bottom: 4px; }
.system-error span { color: var(--text-muted); font-size: 0.8rem; }
.kb-manager {
  margin: 8px 0 18px;
  padding: 16px;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
}
.kb-manager-heading {
  margin: 0 0 4px;
  color: var(--text);
  font-size: 0.96rem;
  font-weight: 740;
}
.kb-manager-copy {
  margin: 0 0 12px;
  color: var(--text-muted);
  font-size: 0.8rem;
}
::selection { background: var(--accent); color: var(--accent-ink); }
* { scrollbar-color: var(--border-strong) var(--bg); }
::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb {
  background: var(--border-strong);
  border: 2px solid var(--bg);
  border-radius: 8px;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] {
  visibility: hidden !important;
  height: 0 !important;
}
.stAppToolbar { display: none !important; }
.block-container {
  max-width: 1480px !important;
  padding-top: 1rem !important;
  padding-bottom: 5.5rem !important;
}

.stMarkdown, .stMarkdown p, .stMarkdown li,
div[data-testid="stMarkdownContainer"], div[data-testid="stText"] {
  color: var(--text);
  line-height: 1.65;
}
.stCaptionContainer, small {
  color: var(--text-muted) !important;
  font-size: 0.82rem !important;
}
h1, h2, h3 {
  color: var(--text) !important;
  letter-spacing: -0.025em;
}

/* Application bar */
.app-shell-header {
  min-height: 76px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 12px 16px;
  margin: 0 0 12px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.brand-cluster { display: flex; align-items: center; gap: 13px; min-width: 0; }
.brand-mark {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  background: var(--accent);
  color: var(--accent-ink);
  border-radius: 12px;
  font-weight: 850;
  letter-spacing: -0.06em;
}
.brand-copy { min-width: 0; }
.brand-title {
  margin: 0;
  color: var(--text);
  font-size: 1.05rem;
  font-weight: 780;
  line-height: 1.25;
}
.app-shell-header h1.brand-title {
  margin: 0 !important;
  padding: 0 !important;
  font-size: 1.05rem !important;
  line-height: 1.25 !important;
  font-family: var(--font-display) !important;
  font-weight: 400 !important;
}
.brand-subtitle {
  margin-top: 3px;
  color: var(--text-muted);
  font-size: 0.76rem;
  line-height: 1.35;
}
.header-status {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-muted);
  font-size: 0.78rem;
  white-space: nowrap;
}
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent);
}

/* Explicit three-step task model */
.step-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin: 0 0 18px;
}
.step-item {
  display: flex;
  align-items: center;
  gap: 9px;
  min-height: 42px;
  padding: 8px 12px;
  color: var(--text-muted);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  font-size: 0.8rem;
}
.step-item.is-current {
  color: var(--text);
  border-bottom-color: var(--accent);
}
.step-item.is-complete {
  color: var(--text-muted);
  border-bottom-color: color-mix(in srgb, var(--accent) 45%, var(--border));
}
.step-item.is-complete .step-number {
  color: var(--accent);
  background: var(--accent-soft);
}
.step-number {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  border-radius: 50%;
  color: var(--text-muted);
  background: var(--surface-strong);
  font-size: 0.72rem;
  font-variant-numeric: tabular-nums;
}
.step-item.is-current .step-number {
  color: var(--accent-ink);
  background: var(--accent);
}

/* Workspace panels */
div[data-testid="stHorizontalBlock"] {
  align-items: flex-start;
}
.workspace-heading {
  margin: 0 0 4px;
  color: var(--text);
  font-size: 1rem;
  font-weight: 760;
}
.workspace-copy {
  margin: 0 0 14px;
  color: var(--text-muted);
  font-size: 0.82rem;
  line-height: 1.55;
}
.section-label {
  margin: 22px 0 8px;
  color: var(--text);
  font-size: 0.88rem;
  font-weight: 720;
}
.trust-note {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  padding: 10px 12px;
  margin: 0 0 12px;
  color: var(--text-muted);
  background: var(--accent-soft);
  border-radius: var(--radius-sm);
  font-size: 0.78rem;
  line-height: 1.5;
}
.trust-symbol {
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  color: var(--accent);
  font-weight: 800;
}
.material-symbols-rounded {
  font-family: "Material Symbols Rounded" !important;
  font-weight: normal;
  font-style: normal;
  font-size: 18px;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
  word-wrap: normal;
  direction: ltr;
  font-feature-settings: "liga";
  -webkit-font-feature-settings: "liga";
}
.consult-jump {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
  padding: 8px 12px;
  color: var(--accent) !important;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  text-decoration: none !important;
  font-size: 0.82rem;
  font-weight: 650;
}
.consult-jump:hover {
  color: var(--accent-hover) !important;
  border-color: var(--accent);
  background: var(--accent-soft);
}
.analysis-summary {
  padding: 12px 14px;
  margin: 10px 0;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.analysis-summary strong { color: var(--text); }
.analysis-summary span { color: var(--text-muted); font-size: 0.8rem; }
.quick-prompts {
  color: var(--text-muted);
  font-size: 0.78rem;
  margin: 4px 0 10px;
}

/* Streamlit controls */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
  min-height: 44px;
  color: var(--text) !important;
  background: var(--surface-alt) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  padding: 8px 14px !important;
  font-size: 0.84rem !important;
  font-weight: 650 !important;
  box-shadow: none !important;
  transition: background 180ms var(--ease), border-color 180ms var(--ease),
    color 180ms var(--ease) !important;
}
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
  background: var(--surface-strong) !important;
  border-color: var(--border-strong) !important;
}
div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
  color: var(--accent-ink) !important;
  background: var(--accent) !important;
  border-color: var(--accent) !important;
}
div.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
  background: var(--accent-hover) !important;
  border-color: var(--accent-hover) !important;
}
button:focus-visible, input:focus-visible, textarea:focus-visible,
[tabindex="0"]:focus-visible {
  outline: 3px solid color-mix(in srgb, var(--accent) 38%, transparent) !important;
  outline-offset: 2px !important;
  box-shadow: none !important;
}
button:disabled { opacity: 0.55 !important; cursor: not-allowed !important; }
button[data-testid="stPopoverButton"] {
  min-height: 44px !important;
  color: var(--text) !important;
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
}
button[data-testid="stPopoverButton"]:hover {
  background: var(--surface-strong) !important;
  border-color: var(--border-strong) !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div {
  color: var(--text) !important;
  background: var(--surface-alt) !important;
  border-color: var(--border) !important;
}
input, textarea { color: var(--text) !important; caret-color: var(--accent); }
input::placeholder, textarea::placeholder { color: var(--text-dim) !important; }
div[data-baseweb="select"] svg,
div[data-baseweb="select"] [role="button"] svg,
button[data-testid="stPopoverButton"] svg,
button[data-testid="stBaseButton-headerNoPadding"] svg {
  color: var(--text) !important;
  fill: var(--text) !important;
}
div[data-baseweb="select"] svg path,
button[data-testid="stPopoverButton"] svg path,
button[data-testid="stBaseButton-headerNoPadding"] svg path {
  fill: currentColor !important;
}

div[data-testid="stExpander"] {
  background: transparent !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  overflow: hidden;
}
div[data-testid="stExpander"] details > summary {
  min-height: 48px;
  color: var(--text) !important;
  background: var(--surface-alt) !important;
}
div[data-testid="stFileUploader"] {
  padding: 0.65rem;
  background: var(--surface-alt);
  border: 1px dashed var(--border-strong);
  border-radius: var(--radius-md);
}
[data-testid="stFileUploaderDropzone"] {
  min-height: 136px;
  color: var(--text) !important;
  background: var(--surface-alt) !important;
}
div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"] {
  color: var(--text) !important;
  background: var(--surface) !important;
  border-color: var(--border-strong) !important;
}
[data-testid="stFileUploaderDropzone"] button [data-testid="stMarkdownContainer"] p {
  font-size: 0 !important;
}
[data-testid="stFileUploaderDropzone"] button [data-testid="stMarkdownContainer"] p::after {
  content: "选择照片";
  font-size: 0.82rem;
}
[data-testid="stFileUploaderDropzoneInstructions"] span {
  font-size: 0 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {
  content: "单张图片不超过 200MB · JPG、PNG、WEBP";
  color: var(--text-muted);
  font-size: 0.76rem;
}
.st-key-kb_upload [data-testid="stFileUploaderDropzone"] button [data-testid="stMarkdownContainer"] p::after {
  content: "选择知识文档";
}
.st-key-kb_upload [data-testid="stFileUploaderDropzoneInstructions"] span::after {
  content: "单个文档不超过 10MB · TXT（UTF-8）";
}
div[data-testid="stDataEditor"] {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
}
div[data-testid="stAlert"],
div[data-testid="stStatusWidget"] {
  color: var(--text) !important;
  background: var(--surface-alt) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: none !important;
}

/* Chat */
div[data-testid="stChatMessage"] {
  margin: 0 0 12px;
  padding: 14px 16px !important;
  color: var(--text) !important;
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: 0 8px 24px var(--shadow-color) !important;
}
div[data-testid="stChatMessage"][data-role="user"],
div[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) {
  max-width: 82%;
  margin-left: auto;
  background: var(--accent-soft) !important;
  border-color: color-mix(in srgb, var(--accent) 35%, var(--border)) !important;
}
div[data-testid="stChatMessage"][data-role="assistant"],
div[data-testid="stChatMessage"]:has([aria-label="Chat message from assistant"]) {
  max-width: 94%;
  margin-right: auto;
}
.stChatMessage [data-testid="chatAvatarIcon"] {
  width: 34px !important;
  height: 34px !important;
  color: var(--accent-ink) !important;
  background: var(--accent) !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 800;
}
div[data-testid="stChatInput"] {
  background: var(--surface) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: 0 12px 34px var(--shadow-color) !important;
}
div[data-testid="stChatInput"] > div,
div[data-testid="stChatInput"] > div > div,
div[data-testid="stChatInput"] [data-testid="stChatInputTextArea"] {
  color: var(--text) !important;
  background: var(--surface) !important;
  border-color: var(--border) !important;
}
div[data-testid="stChatInput"]:focus-within {
  border-color: var(--accent) !important;
}
div[data-testid="stChatInput"] button {
  min-width: 44px !important;
  min-height: 44px !important;
  color: var(--accent-ink) !important;
  background: var(--accent) !important;
  border-radius: 10px !important;
}

/* Unified recommendation content */
.taobao-card {
  padding: 14px;
  margin: 12px 0;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.taobao-card-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  padding-bottom: 10px;
  margin-bottom: 10px;
  border-bottom: 1px solid var(--border);
  color: var(--text);
  font-size: 0.86rem;
  font-weight: 730;
}
.taobao-subtitle, .taobao-footer {
  color: var(--text-muted);
  font-size: 0.74rem;
  font-weight: 450;
}
.taobao-items { display: grid; gap: 7px; }
.tab-item-link {
  min-height: 40px;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 7px 10px;
  color: var(--text) !important;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  text-decoration: none !important;
  transition: border-color 180ms var(--ease), background 180ms var(--ease);
}
.tab-item-link:hover {
  color: var(--text) !important;
  background: var(--accent-soft);
  border-color: var(--accent);
}
.tab-item-icon { color: var(--accent); font-weight: 800; }
.tab-item-name { flex: 1; font-size: 0.8rem; }
.tab-item-arrow { color: var(--text-muted); }
.taobao-footer { margin-top: 9px; text-align: left; }

.image-gallery { margin: 20px 0 0; }
.gallery-title {
  margin: 0 0 10px;
  color: var(--text);
  font-size: 0.9rem;
  font-weight: 740;
}
.gallery-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 10px;
}
.gallery-item {
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.gallery-item-footer {
  padding: 8px 10px;
  color: var(--text-muted);
  background: var(--surface-alt);
  font-size: 0.75rem;
}

@media (max-width: 900px) {
  .block-container { padding: 0.75rem 0.9rem 5rem !important; }
  .app-shell-header { min-height: 64px; padding: 10px 4px; }
  .header-status { display: none; }
  .step-strip { gap: 4px; }
  .step-item { padding: 7px 8px; font-size: 0.74rem; }
  div[data-testid="stHorizontalBlock"] {
    gap: 0.9rem !important;
  }
  .auth-brand { min-height: auto; padding: 26px; }
  .auth-statement { margin: 34px 0; }
  .auth-statement h1 { max-width: 14ch; font-size: clamp(2rem, 8vw, 3.3rem) !important; }
}

@media (max-width: 640px) {
  .app-shell-header h1.brand-title { font-size: 1rem !important; }
  .brand-subtitle { font-size: 0.71rem; }
  .brand-mark { width: 38px; height: 38px; border-radius: 10px; }
  .app-shell-header { min-height: 60px; }
  .step-item { align-items: flex-start; min-height: 52px; }
  .step-item span:last-child { line-height: 1.3; }
  div[data-testid="stChatMessage"][data-role="user"],
  div[data-testid="stChatMessage"][data-role="assistant"] {
    max-width: 100%;
  }
  .taobao-card-header { align-items: flex-start; flex-direction: column; gap: 2px; }
  .auth-shell { min-height: auto; }
  .auth-brand { padding: 22px 18px; }
  .auth-statement { margin: 28px 0; }
  .auth-statement h1 { font-size: 2rem !important; }
  .auth-capabilities { grid-template-columns: 1fr; }
  .auth-capability { padding: 10px 0; }
  .auth-capability + .auth-capability { padding-left: 0; border-left: 0; border-top: 1px solid var(--border); }
  .auth-panel { padding: 20px 2px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}
</style>
"""
    replacements = {
        "__COLOR_SCHEME__": palette["color_scheme"],
        "__BG__": palette["bg"],
        "__SURFACE__": palette["surface"],
        "__SURFACE_ALT__": palette["surface_alt"],
        "__SURFACE_STRONG__": palette["surface_strong"],
        "__TEXT__": palette["text"],
        "__TEXT_MUTED__": palette["text_muted"],
        "__TEXT_DIM__": palette["text_dim"],
        "__ACCENT__": palette["accent"],
        "__ACCENT_HOVER__": palette["accent_hover"],
        "__ACCENT_SOFT__": palette["accent_soft"],
        "__ACCENT_INK__": palette["accent_ink"],
        "__GOLD__": palette["gold"],
        "__BORDER__": palette["border"],
        "__BORDER_STRONG__": palette["border_strong"],
        "__DANGER__": palette["danger"],
        "__SHADOW__": palette["shadow"],
        "__DISPLAY_FONT_DATA__": _DISPLAY_FONT_DATA,
    }
    for placeholder, value in replacements.items():
        css = css.replace(placeholder, value)
    return css


CUSTOM_CSS = get_custom_css()
