---
name: 凯尔希穿搭诊断工作台
description: 冷静、精准而克制的罗德岛临床穿搭工作台视觉系统
colors:
  night-bg: "#0d1210"
  night-surface: "#141b17"
  night-surface-alt: "#19221d"
  night-surface-strong: "#202c25"
  night-text: "#f1f5f2"
  night-text-muted: "#afbeb5"
  night-text-dim: "#829188"
  night-medicinal-green: "#73d13d"
  night-medicinal-green-hover: "#86e64a"
  night-medicinal-green-soft: "#1d321f"
  night-accent-ink: "#091006"
  night-brass: "#c8a75d"
  night-border: "#2c3a31"
  night-border-strong: "#435447"
  night-danger: "#ff7b72"
  mist-bg: "#edf1ed"
  mist-surface: "#ffffff"
  mist-surface-alt: "#f4f7f4"
  mist-surface-strong: "#e5ebe6"
  mist-text: "#172019"
  mist-text-muted: "#53645a"
  mist-text-dim: "#6f7f75"
  mist-medicinal-green: "#3e8f2d"
  mist-medicinal-green-hover: "#317623"
  mist-medicinal-green-soft: "#e0efdc"
  mist-accent-ink: "#ffffff"
  mist-brass: "#8c6a25"
  mist-border: "#d1dbd3"
  mist-border-strong: "#aab9ae"
  mist-danger: "#b42318"
typography:
  display:
    fontFamily: '"Rhodes Display", "PingFang SC", "Microsoft YaHei", sans-serif'
    fontSize: "1.05rem"
    fontWeight: 400
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  headline:
    fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
    fontSize: "1rem"
    fontWeight: 760
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  title:
    fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
    fontSize: "0.88rem"
    fontWeight: 720
    lineHeight: 1.5
    letterSpacing: "normal"
  body:
    fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
    fontSize: "0.82rem"
    fontWeight: 400
    lineHeight: 1.65
    letterSpacing: "normal"
  label:
    fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
    fontSize: "0.78rem"
    fontWeight: 650
    lineHeight: 1.5
    letterSpacing: "normal"
rounded:
  sm: "10px"
  md: "14px"
  lg: "16px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
components:
  button-primary:
    backgroundColor: "{colors.night-medicinal-green}"
    textColor: "{colors.night-accent-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.night-medicinal-green-hover}"
    textColor: "{colors.night-accent-ink}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
    height: "44px"
  button-secondary:
    backgroundColor: "{colors.night-surface-alt}"
    textColor: "{colors.night-text}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
    height: "44px"
  card:
    backgroundColor: "{colors.night-surface}"
    textColor: "{colors.night-text}"
    rounded: "{rounded.md}"
    padding: "14px 16px"
  input:
    backgroundColor: "{colors.night-surface}"
    textColor: "{colors.night-text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "12px 14px"
    height: "44px"
---

# Design System: 凯尔希穿搭诊断工作台

## Overview

**Creative North Star: "凯尔希临床穿搭工作台"**

这个系统把穿搭咨询组织成一张冷静、精准、可操作的临床工作台：照片证据、识别状态、咨询上下文和方案行动同时在场。罗德岛与凯尔希的身份由深炭黑与银白表面、药剂绿状态信号、极少量黄铜金，以及专业而略带角色感的语言共同建立。

视觉表达克制而不冷漠。层级主要依靠明度差、细边框和清晰密度形成，柔和偏移阴影只托起需要持续注意的对话与输入区域；拒绝霓虹、泛光和装饰性角色图像。品牌个性存在于精确的小细节中，不盖过穿搭诊断任务。

**Key Characteristics:**

- 战术临床气质，冷静、精准、专业。
- 深浅双主题共享药剂绿识别色与同一层级结构。
- 细线分区、克制圆角、柔和偏移阴影。
- 角色字体只用于品牌标题，操作文本优先可读性。
- Material Symbols Rounded 提供统一的线性图标语言。

## Colors

调色板以深炭黑或晨雾银白为基底，药剂绿承担操作与状态，黄铜金只作稀少的角色线索。

### Primary

- **夜班药剂绿**：深色主题中的主操作、当前步骤、在线状态、图标重点与文本选择色。
- **晨雾药剂绿**：浅色主题中对应的主操作与状态色，经过压暗以维持白底对比度。
- **药剂绿悬停色**：仅用于可交互元素的悬停反馈，不扩散为大面积背景。
- **药剂绿软底**：用于信任提示、用户消息和已完成状态，把强调控制在低饱和表面层。

### Secondary

- **黄铜金**：保存、评级或角色身份等少量高价值提示；不能与药剂绿争夺主操作地位。

### Neutral

- **深炭背景与层叠表面**：`罗德岛夜班`通过背景、基础表面、替代表面和强表面四级明度组织信息。
- **晨雾背景与层叠表面**：`晨雾诊室`以灰绿纸面和白色工作台构成相同的四级层次。
- **银白与墨绿文字**：正文、次要信息和弱提示均有独立层级；不要只靠透明度猜测语义。
- **细线边框**：普通与强边框分开承担分区、输入边界和悬停强化。
- **临床警示红**：只用于错误或危险状态，不替代品牌强调色。

### Named Rules

**The 药剂绿信号 Rule.** 药剂绿表示当前、可执行或已确认；同一视口中保持稀少，让每一次出现都有明确操作含义。

**The 双主题同构 Rule.** 深浅主题可以改变明度与对比，但不得改变颜色的语义角色、信息层级或组件结构。

## Typography

**Display Font:** Rhodes Display（自托管 OFL ZCOOL 子集；系统中文字体回退）  
**Body Font:** 系统 CJK 无衬线栈（Apple / PingFang SC / Microsoft YaHei / Noto Sans CJK SC）

**Character:** 品牌标题带有克制的罗德岛识别性，其他文本保持诊断工具所需的清晰、紧凑与稳定。字体差异是签名，不是装饰层。

### Hierarchy

- **Display**（400，1.05rem，1.25）：仅用于应用栏品牌标题。
- **Headline**（760，1rem，1.25）：工作区主标题，建立左右任务区的清晰入口。
- **Title**（720，0.88rem，1.5）：区段标签和卡片标题。
- **Body**（400，0.82rem，1.65）：说明、对话和操作上下文，优先中文阅读舒适度。
- **Label**（650，0.78rem，1.5）：按钮、步骤与紧凑状态标签；保留自然中文书写，不强制全大写。

### Named Rules

**The 单点角色字体 Rule.** Rhodes Display 只出现在品牌标题；输入、按钮、数据和长文本全部使用系统 CJK 字体栈。

## Layout

桌面工作区使用最大宽度 1480px 的居中容器。低矮应用栏与三步任务条固定叙事顺序，主体按 36/64 比例并排：左侧承载照片证据与人工确认，右侧承载咨询、解释与方案行动。24px 级间距用于主要区域，8–16px 用于组件内部节奏。

在 900px 以下，工作区切换为纵向堆叠，容器左右留白收紧，应用栏降至 64px，状态文字隐藏；在 640px 以下，品牌标记与标题再收紧，步骤单元允许两行，消息宽度改为 100%。主操作无论设备都保持至少 44px 的触控高度。

**The 证据与方案同场 Rule.** 宽屏必须维持照片诊断与穿搭方案的双栏关系；窄屏按证据在前、方案在后的顺序堆叠，不改写任务顺序。

## Elevation & Depth

系统以色调分层和细边框为主，阴影为辅。大多数控件与提示在静止状态保持平面；对话消息使用低幅柔影，聊天输入使用更深但仍柔和的偏移阴影，以提示持续交互焦点。深浅主题分别使用黑色与灰绿透明影色，禁止霓虹光晕。

### Shadow Vocabulary

- **对话柔影**（`0 8px 24px var(--shadow-color)`）：仅托起用户与顾问消息。
- **输入聚焦影**（`0 12px 34px var(--shadow-color)`）：用于持续可用的聊天输入区域。
- **平面控件**（`none`）：按钮、警报和普通表面默认不投影。

**The 色调先于阴影 Rule.** 先用表面明度和 1px 边框建立层级；只有持续对话与输入层可以使用偏移阴影。

## Shapes

圆角采用 10/14/16px 三档：10px 用于动作、紧凑链接与头像；14px 用于卡片、输入、消息和展开区；16px 保留给更大的容器。状态编号使用正圆，分区线维持 1px，上传区以虚线边框表达可投放性。

**The 克制圆角 Rule.** 组件可以温和但不能胶囊化；除状态圆点与步骤编号外，不使用全圆角轮廓。

## Components

### Buttons

- **Shape:** 紧凑矩形配小圆角（10px），所有主要动作至少 44px 高。
- **Primary:** 药剂绿底配深色或白色高对比文字，内部留白为 8px 14px。
- **Hover / Focus:** 180ms 标准缓动切换表面、边框与文字；键盘焦点使用 3px 半透明药剂绿轮廓并外移 2px。
- **Secondary / Ghost:** 替代表面或透明表面配细边框；悬停时提升一级表面并加强边框，不位移、不发光。

### Chips

- **Style:** 快捷场景使用并排的次级按钮结构，而不是装饰性胶囊；药剂绿只出现在选中或可执行状态。
- **State:** 当前步骤使用绿色编号与底边，已完成步骤使用软绿编号，未来步骤保持中性。

### Cards / Containers

- **Corner Style:** 中圆角（14px）。
- **Background:** 基础表面承载主要内容，替代表面用于卡内分组和分析摘要。
- **Shadow Strategy:** 普通卡片保持平面；聊天消息才使用对话柔影。
- **Border:** 1px 普通边框，交互悬停时升级为强边框或药剂绿边框。
- **Internal Padding:** 紧凑卡片通常使用 14–16px。

### Inputs / Fields

- **Style:** 替代表面或基础表面、1px 边框、中圆角（14px），输入文字使用正文层级。
- **Focus:** 边框切换为药剂绿；键盘焦点使用清晰轮廓，不用发光。
- **Error / Disabled:** 错误使用临床警示红；禁用操作降至 55% 不透明度并取消指针暗示。

### Navigation

应用栏以 42px 药剂绿品牌标记、单点角色字体标题与低对比副标题构成；桌面右侧显示在线状态，窄屏隐藏该次要信息。三步任务条使用等宽格、42px 最小高度和底边状态线，保持明确进程而不模拟传统网站导航。

### Trust Note

隐私和证据说明使用药剂绿软底、10px 小圆角、18px Material Symbols Rounded 图标和紧凑正文。它的语气是临床说明，而不是营销横幅。

### Chat Workspace

顾问消息最大宽度为 94%，用户消息为 82% 并使用药剂绿软底；移动端统一为 100%。输入框保持可见，以 44px 的绿色发送动作作为当前流程的最终操作锚点。

## Do's and Don'ts

### Do:

- **Do** 让药剂绿只标记当前、可执行、已确认或在线状态。
- **Do** 用四级表面、细边框和有限阴影共同建立层级。
- **Do** 在 900px 以下按“照片证据 → 咨询方案”顺序堆叠，并保留 44px 操作目标。
- **Do** 使用 Material Symbols Rounded 保持图标笔画与语义一致。
- **Do** 在 `prefers-reduced-motion: reduce` 下把动画和过渡压缩到近乎静止。

### Don't:

- **Don't** 使用霓虹渐变、泛光边框或高饱和大面积绿色。
- **Don't** 把 Rhodes Display 扩展到正文、输入或数据密集区域。
- **Don't** 用未经授权的角色立绘替代产品身份；让配色、语言和结构承担角色感。
- **Don't** 用阴影替代边框和色调层级，也不要让静态按钮漂浮。
- **Don't** 在移动端并排挤压双栏，或隐藏核心诊断步骤和主要动作。
