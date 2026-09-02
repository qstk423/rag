"""穿搭图像分析的结构化数据模型。"""
from pydantic import BaseModel, ConfigDict, Field, field_validator


UNKNOWN = "无法可靠判断"


class GarmentAttribute(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    category: str = Field(default=UNKNOWN, max_length=40)
    color: str = Field(default=UNKNOWN, max_length=40)
    pattern: str = Field(default=UNKNOWN, max_length=40)
    fit: str = Field(default=UNKNOWN, max_length=40)
    material: str = Field(default=UNKNOWN, max_length=40)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class VisibleTraits(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    body_shape: str = Field(default=UNKNOWN, max_length=80)
    skin_tone: str = Field(default=UNKNOWN, max_length=80)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class FashionVisionAnalysis(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    garments: list[GarmentAttribute] = Field(default_factory=list, max_length=12)
    overall_style: list[str] = Field(default_factory=list, max_length=8)
    color_palette: list[str] = Field(default_factory=list, max_length=8)
    visible_traits: VisibleTraits = Field(default_factory=VisibleTraits)
    strengths: list[str] = Field(default_factory=list, max_length=8)
    possible_issues: list[str] = Field(default_factory=list, max_length=8)
    warnings: list[str] = Field(default_factory=list, max_length=8)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)

    @field_validator(
        "overall_style", "color_palette", "strengths", "possible_issues", "warnings"
    )
    @classmethod
    def clean_string_lists(cls, values: list[str]) -> list[str]:
        cleaned = []
        for value in values:
            item = str(value).strip()[:100]
            if item and item not in cleaned:
                cleaned.append(item)
        return cleaned

    def to_context(self) -> str:
        """转为适合 RAG 检索和回答模型使用的简洁文本。"""
        lines = ["【用户已确认的图片分析】"]
        for index, garment in enumerate(self.garments, 1):
            lines.append(
                f"单品{index}：{garment.category}，颜色={garment.color}，"
                f"图案={garment.pattern}，版型={garment.fit}，材质={garment.material}"
            )
        if self.overall_style:
            lines.append("整体风格：" + "、".join(self.overall_style))
        if self.color_palette:
            lines.append("主要配色：" + "、".join(self.color_palette))
        if self.visible_traits.body_shape != UNKNOWN:
            lines.append("可见体型特征（仅图像推测）：" + self.visible_traits.body_shape)
        if self.visible_traits.skin_tone != UNKNOWN:
            lines.append("可见肤色倾向（仅图像推测）：" + self.visible_traits.skin_tone)
        if self.strengths:
            lines.append("当前优点：" + "；".join(self.strengths))
        if self.possible_issues:
            lines.append("可能问题：" + "；".join(self.possible_issues))
        if self.warnings:
            lines.append("识别限制：" + "；".join(self.warnings))
        return "\n".join(lines)

