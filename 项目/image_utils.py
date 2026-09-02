"""用户上传图片的校验、缩放与内存编码。"""
from dataclasses import dataclass
import base64
import hashlib
import io

from PIL import Image, ImageOps, UnidentifiedImageError


ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


class ImageValidationError(ValueError):
    """图片不符合上传要求。"""


@dataclass(frozen=True)
class ProcessedImage:
    data: bytes
    mime_type: str
    width: int
    height: int
    sha256: str

    @property
    def data_uri(self) -> str:
        encoded = base64.b64encode(self.data).decode("ascii")
        return f"data:{self.mime_type};base64,{encoded}"


def process_uploaded_image(
    raw_data: bytes,
    *,
    max_upload_bytes: int = 10 * 1024 * 1024,
    max_pixels: int = 20_000_000,
    max_dimension: int = 2048,
    jpeg_quality: int = 88,
) -> ProcessedImage:
    """校验真实图片内容，纠正方向并压缩为便于 VLM 传输的 JPEG。"""
    if not raw_data:
        raise ImageValidationError("图片内容为空")
    if len(raw_data) > max_upload_bytes:
        raise ImageValidationError(
            f"图片过大，请上传不超过 {max_upload_bytes // 1024 // 1024}MB 的图片"
        )

    try:
        with Image.open(io.BytesIO(raw_data)) as probe:
            image_format = (probe.format or "").upper()
            width, height = probe.size
            probe.verify()
        if image_format not in ALLOWED_FORMATS:
            raise ImageValidationError("仅支持 JPG、PNG 和 WebP 图片")
        if width < 64 or height < 64:
            raise ImageValidationError("图片尺寸过小，宽高至少为 64 像素")
        if width * height > max_pixels:
            raise ImageValidationError("图片像素过高，请先缩小后重试")

        with Image.open(io.BytesIO(raw_data)) as source:
            image = ImageOps.exif_transpose(source)
            image.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
            if image.mode in ("RGBA", "LA") or "transparency" in image.info:
                rgba = image.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")

            output = io.BytesIO()
            image.save(output, format="JPEG", quality=jpeg_quality, optimize=True)
            data = output.getvalue()
            final_width, final_height = image.size
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError("无法读取该图片，文件可能已损坏") from exc

    return ProcessedImage(
        data=data,
        mime_type="image/jpeg",
        width=final_width,
        height=final_height,
        sha256=hashlib.sha256(data).hexdigest(),
    )

