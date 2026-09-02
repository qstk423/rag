"""通义视觉模型的穿搭属性提取服务。"""
import json
import re
from typing import Any

from dashscope import MultiModalConversation
from pydantic import ValidationError

import config_data as config
from image_utils import ProcessedImage
from vision_schemas import FashionVisionAnalysis


class VisionAnalysisError(RuntimeError):
    """视觉分析未能完成。"""


VISION_PROMPT = """
你是穿搭图像属性提取器。只分析图中真实可见的服饰与搭配信息。
禁止推断人物身份、种族、健康、职业、精确年龄或其他不可见信息。
体型和肤色受姿势、光线或遮挡影响时，必须写“无法可靠判断”。
不确定的服饰属性同样写“无法可靠判断”，不要编造品牌、价格和材质。

请只输出一个 JSON 对象，不要 Markdown，格式如下：
{
  "garments": [
    {
      "category": "单品类别",
      "color": "主要颜色",
      "pattern": "图案",
      "fit": "版型",
      "material": "可见材质或无法可靠判断",
      "confidence": 0.0
    }
  ],
  "overall_style": ["风格词"],
  "color_palette": ["主要颜色"],
  "visible_traits": {
    "body_shape": "仅与穿搭相关的可见体型特征或无法可靠判断",
    "skin_tone": "肤色冷暖倾向或无法可靠判断",
    "confidence": 0.0
  },
  "strengths": ["当前搭配优点"],
  "possible_issues": ["可能存在的搭配问题"],
  "warnings": ["遮挡、光线、分辨率等识别限制"],
  "confidence": 0.0
}
所有 confidence 必须为 0 到 1 之间的数字。garments 最多 12 件。
""".strip()


def _value(obj: Any, key: str, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _extract_response_text(response) -> str:
    output = _value(response, "output")
    choices = _value(output, "choices", []) or []
    if not choices:
        raise VisionAnalysisError("视觉模型未返回分析结果")
    message = _value(choices[0], "message", {})
    content = _value(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        texts = []
        for part in content:
            text = _value(part, "text")
            if text:
                texts.append(str(text))
        return "\n".join(texts).strip()
    return str(content).strip()


def _parse_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise VisionAnalysisError("视觉模型返回了无法解析的结果")
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise VisionAnalysisError("视觉模型返回了无法解析的结果") from exc
    if not isinstance(value, dict):
        raise VisionAnalysisError("视觉模型返回格式不正确")
    return value


class VisionService:
    def __init__(self, client=None):
        self.client = client or MultiModalConversation
        self.model = config.vision_model
        self.enabled = config.vision_enabled

    def analyze(self, image: ProcessedImage) -> FashionVisionAnalysis:
        if not self.enabled:
            raise VisionAnalysisError("图片分析功能已在配置中关闭")
        messages = [
            {"role": "system", "content": [{"text": VISION_PROMPT}]},
            {
                "role": "user",
                "content": [
                    {"image": image.data_uri},
                    {"text": "请分析这张穿搭图片并严格输出 JSON。"},
                ],
            },
        ]
        try:
            response = self.client.call(
                model=self.model,
                messages=messages,
                api_key=config.DASHSCOPE_API_KEY or None,
                response_format={"type": "json_object"},
                temperature=0.1,
            )
        except Exception as exc:
            raise VisionAnalysisError(f"视觉分析请求失败：{type(exc).__name__}") from exc

        status_code = _value(response, "status_code", 200)
        if status_code != 200:
            request_id = _value(response, "request_id", "")
            message = _value(response, "message", "未知错误")
            suffix = f"（request_id={request_id}）" if request_id else ""
            raise VisionAnalysisError(f"视觉模型调用失败：{message}{suffix}")

        try:
            return FashionVisionAnalysis.model_validate(
                _parse_json(_extract_response_text(response))
            )
        except ValidationError as exc:
            raise VisionAnalysisError("视觉模型返回的属性不符合约定") from exc

