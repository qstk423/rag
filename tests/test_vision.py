import io
import json
import pathlib
import sys
import unittest

from PIL import Image


PROJECT_DIR = pathlib.Path(__file__).resolve().parents[1] / "项目"
sys.path.insert(0, str(PROJECT_DIR))

from image_utils import ImageValidationError, process_uploaded_image
from vision_schemas import FashionVisionAnalysis, UNKNOWN
from vision_service import VisionAnalysisError, VisionService


def make_image_bytes(size=(320, 240), mode="RGB", image_format="PNG") -> bytes:
    image = Image.new(mode, size, (120, 160, 200) if mode == "RGB" else (120, 160, 200, 128))
    output = io.BytesIO()
    image.save(output, format=image_format)
    return output.getvalue()


def valid_analysis_payload() -> dict:
    return {
        "garments": [{
            "category": "衬衫", "color": "浅蓝色", "pattern": "纯色",
            "fit": "宽松", "material": UNKNOWN, "confidence": 0.9,
        }],
        "overall_style": ["简约", "休闲"],
        "color_palette": ["浅蓝色"],
        "visible_traits": {
            "body_shape": UNKNOWN, "skin_tone": UNKNOWN, "confidence": 0.2,
        },
        "strengths": ["配色清爽"],
        "possible_issues": ["轮廓偏宽松"],
        "warnings": ["下装遮挡"],
        "confidence": 0.85,
    }


class ImageUtilsTests(unittest.TestCase):
    def test_valid_png_is_normalized_to_jpeg(self):
        processed = process_uploaded_image(make_image_bytes())
        self.assertEqual(processed.mime_type, "image/jpeg")
        self.assertEqual((processed.width, processed.height), (320, 240))
        self.assertTrue(processed.data.startswith(b"\xff\xd8"))
        self.assertTrue(processed.data_uri.startswith("data:image/jpeg;base64,"))

    def test_large_dimensions_are_downscaled(self):
        processed = process_uploaded_image(
            make_image_bytes(size=(2400, 1200)), max_dimension=600
        )
        self.assertEqual((processed.width, processed.height), (600, 300))

    def test_transparent_image_gets_safe_background(self):
        processed = process_uploaded_image(make_image_bytes(mode="RGBA"))
        with Image.open(io.BytesIO(processed.data)) as image:
            self.assertEqual(image.mode, "RGB")

    def test_invalid_and_oversized_uploads_are_rejected(self):
        with self.assertRaises(ImageValidationError):
            process_uploaded_image(b"not an image")
        with self.assertRaises(ImageValidationError):
            process_uploaded_image(make_image_bytes(), max_upload_bytes=10)


class VisionSchemaTests(unittest.TestCase):
    def test_context_contains_confirmed_clothing_attributes(self):
        analysis = FashionVisionAnalysis.model_validate(valid_analysis_payload())
        context = analysis.to_context()
        self.assertIn("衬衫", context)
        self.assertIn("浅蓝色", context)
        self.assertNotIn("可见体型特征", context)

    def test_confidence_must_be_in_range(self):
        payload = valid_analysis_payload()
        payload["confidence"] = 1.5
        with self.assertRaises(ValueError):
            FashionVisionAnalysis.model_validate(payload)


class FakeVisionClient:
    response = None
    last_kwargs = None

    @classmethod
    def call(cls, **kwargs):
        cls.last_kwargs = kwargs
        return cls.response


class VisionServiceTests(unittest.TestCase):
    def setUp(self):
        self.image = process_uploaded_image(make_image_bytes())

    def test_parses_structured_model_response(self):
        FakeVisionClient.response = {
            "status_code": 200,
            "output": {"choices": [{"message": {"content": [
                {"text": "```json\n" + json.dumps(valid_analysis_payload(), ensure_ascii=False) + "\n```"}
            ]}}]},
        }
        result = VisionService(client=FakeVisionClient).analyze(self.image)
        self.assertEqual(result.garments[0].category, "衬衫")
        self.assertEqual(
            FakeVisionClient.last_kwargs["response_format"], {"type": "json_object"}
        )
        image_part = FakeVisionClient.last_kwargs["messages"][1]["content"][0]
        self.assertTrue(image_part["image"].startswith("data:image/jpeg;base64,"))

    def test_api_error_is_converted_to_user_facing_error(self):
        FakeVisionClient.response = {
            "status_code": 400, "message": "bad request", "request_id": "req-1"
        }
        with self.assertRaisesRegex(VisionAnalysisError, "req-1"):
            VisionService(client=FakeVisionClient).analyze(self.image)

    def test_invalid_json_is_rejected(self):
        FakeVisionClient.response = {
            "status_code": 200,
            "output": {"choices": [{"message": {"content": [{"text": "not-json"}]}}]},
        }
        with self.assertRaises(VisionAnalysisError):
            VisionService(client=FakeVisionClient).analyze(self.image)


if __name__ == "__main__":
    unittest.main()
