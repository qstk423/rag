"""
通义万相图片生成服务
基于 DashScope wanx2.0 模型，根据穿搭单品 + 气质标签生成人物效果图
"""
import config_data as config
from dashscope import ImageSynthesis


class ImageGenService:
    def __init__(self):
        self.model = config.image_gen_model
        self.size = config.image_gen_size
        self.enabled = config.image_gen_enabled

    def build_prompt(self, items: list[str], vibe: str = "", traits: str = "") -> str:
        """根据穿搭单品、气质标签和用户特征构建生图 prompt
        Args:
            items: 穿搭单品名称列表
            vibe: 整体风格气质描述
            traits: 用户特征描述（如 "男性, 圆脸, 标准身材, 170cm"）
        """
        items_text = "、".join(items)

        # 优先使用用户特征，否则用默认描述
        if traits and traits != "未指定":
            person_desc = f"一位{traits}的个人"
        else:
            person_desc = "一位气质出众的个人"

        if vibe:
            return (
                f"时尚穿搭展示，{person_desc}身着{items_text}，"
                f"整体呈现{vibe}的风格。"
                f"以展示服装穿搭效果为核心——人物保持自然站姿，"
                f"面部特征根据设定自然呈现，不过度美化或改变。"
                f"服装的版型、面料质感与整体搭配是画面的焦点，"
                f"衣物细节清晰可见。"
                f"全身构图，站立姿态，柔和均匀的自然光线，"
                f"简洁纯色背景，高解析度画质，"
                f"色彩还原真实自然，构图干净。"
            )

        return (
            f"时尚穿搭展示，{person_desc}身着{items_text}。"
            f"以展示服装穿搭效果为核心——人物保持自然站姿，"
            f"面部特征根据设定自然呈现，不过度美化或改变。"
            f"服装的版型、面料质感与整体搭配是画面的焦点，"
            f"衣物细节清晰可见。"
            f"全身构图，站立姿态，柔和均匀的自然光线，"
            f"简洁纯色背景，高解析度画质，"
            f"色彩还原真实自然，构图干净。"
        )

    def generate(self, prompt: str) -> tuple[str | None, str | None]:
        """调用通义万相生成图片，返回 (image_url, error_msg)。
        成功时 error_msg 为 None，失败时 image_url 为 None。"""
        if not self.enabled:
            return None, "生图功能已在配置中关闭"

        try:
            response = ImageSynthesis.call(
                model=self.model,
                prompt=prompt,
                n=1,
                size=self.size,
            )

            if response.status_code == 200:
                if response.output and response.output.results:
                    return response.output.results[0].url, None
                else:
                    return None, "API 返回成功但无图片结果（可能内容审核未通过）"

            # 非 200 状态码
            err_msg = f"API 返回错误码 {response.status_code}"
            if hasattr(response, 'message') and response.message:
                err_msg += f"：{response.message}"
            elif hasattr(response, 'code') and response.code:
                err_msg += f"（{response.code}）"
            return None, err_msg

        except Exception as e:
            return None, f"生图请求异常：{type(e).__name__} — {str(e)}"
