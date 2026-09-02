"""解析模型回复中供程序使用的结构化标签。"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ParsedResponse:
    text: str
    vibe: str
    items: list[str]
    traits: str


def _extract_tag(text: str, tag: str) -> tuple[str, str]:
    pattern = rf"\[{tag}\](.*?)\[/{tag}\]"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    value = match.group(1).strip() if match else ""
    cleaned = re.sub(rf"\n*\s*\[{tag}\].*?\[/{tag}\]", "", text,
                     flags=re.DOTALL | re.IGNORECASE)
    return cleaned, value


def parse_response(text: str) -> ParsedResponse:
    """返回可展示文本和程序所需的气质、单品、用户特征。"""
    cleaned, vibe = _extract_tag(text, "VIBE")
    cleaned, items_raw = _extract_tag(cleaned, "ITEMS")
    cleaned, traits = _extract_tag(cleaned, "TRAITS")

    normalized = re.sub(r"[，、；;]", ",", items_raw)
    items = []
    for raw_item in normalized.split(","):
        item = raw_item.strip()
        if item and item not in items:
            items.append(item)

    return ParsedResponse(
        text=cleaned.strip(),
        vibe=vibe[:40],
        items=items[:6],
        traits=traits[:200],
    )
