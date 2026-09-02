"""
用户结构化记忆系统
将用户散落在对话中的信息提取为结构化的分层记忆
分类：用户画像、风格偏好、颜色单品偏好、场合天气
"""
import json
from copy import deepcopy
import config_data as config
from storage_utils import atomic_json_dump, safe_user_file


class UserMemoryStore:
    def __init__(self, storage_path=None):
        self.storage_path = storage_path or config.user_memory_directory

    def _filepath(self, session_id: str) -> str:
        return safe_user_file(self.storage_path, session_id)

    def get_memory(self, session_id: str = "user_001") -> dict:
        """读取当前存储的记忆"""
        filepath = self._filepath(session_id)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return self._normalize_memory(json.load(f))
        except (FileNotFoundError, json.JSONDecodeError):
            return self._empty_memory()

    def _empty_memory(self) -> dict:
        return {
            "user_profile": {},
            "style_preferences": [],
            "color_item": {},
            "occasion_weather": {},
            "feedback": [],
            "collections": []
        }

    def _normalize_memory(self, memory) -> dict:
        """兼容旧数据中的缺失字段或错误空类型。"""
        normalized = self._empty_memory()
        if not isinstance(memory, dict):
            return normalized
        for key, default_value in normalized.items():
            value = memory.get(key)
            if isinstance(value, type(default_value)):
                normalized[key] = value
        return normalized

    def _save_memory(self, session_id: str, memory: dict):
        filepath = self._filepath(session_id)
        atomic_json_dump(memory, filepath, ensure_ascii=False, indent=2)

    def update_from_dialogue(self, session_id: str, user_input: str, ai_response: str, llm) -> dict:
        """用 LLM 从对话中提取用户信息，合并到已有记忆中"""
        memory = self.get_memory(session_id)
        extractable_memory = {
            key: memory[key]
            for key in ("user_profile", "style_preferences", "color_item", "occasion_weather")
        }

        prompt = f"""你是一个智能穿衣顾问的记忆系统。请从以下对话中提取用户信息，更新到已有的记忆结构中。

要求：
1. 只提取对话中【明确提到】的信息，不要猜测
2. 保留原有记忆中的信息（原有信息不动），只补充新出现的信息
3. 如果没有新的信息可以提取，保留原有记忆不变
4. 分类说明：
  - user_profile：用户的个人特征（性别、年龄、身高、体重、肤色、脸型、发色等）
  - style_preferences：用户喜欢的穿搭风格（如简约、复古、街头、通勤、甜美等）
  - color_item：{{ "liked_colors": ["喜欢的颜色"], "avoid_colors": ["不喜欢的颜色"], "liked_items": ["喜欢的单品"], "avoid_items": ["不喜欢的单品"] }}
  - occasion_weather：场合或天气信息（如上班、约会、旅行、夏季、冬季、下雨等）
5. 输出格式为 JSON，只输出 JSON 本身，不要其他文字
6. 不要输出 feedback 和 collections，这两类数据由程序单独管理

当前已有记忆：
{json.dumps(extractable_memory, ensure_ascii=False, indent=2)}

用户最新说的话：
{user_input}

AI 的回复：
{ai_response}

请输出更新后的 JSON 记忆："""

        try:
            resp = llm.invoke(prompt)
            text = resp.content.strip()
            # 清理 markdown 代码块标记
            if "```" in text:
                parts = text.split("```")
                for p in parts:
                    if p.strip().startswith("{") or "user_profile" in p:
                        text = p.strip()
                        break
                if text.startswith("json"):
                    text = text[4:].strip()
            new_info = json.loads(text)
            merged = self._merge_memory(memory, new_info)
            # 保持固定 schema，避免空 feedback/collections 被误存为字典
            empty = self._empty_memory()
            for key, default_value in empty.items():
                if key not in merged or not isinstance(merged[key], type(default_value)):
                    merged[key] = deepcopy(default_value)
            self._save_memory(session_id, merged)
            return merged
        except Exception as e:
            return memory  # 解析失败时返回原记忆

    def add_feedback(self, session_id: str, vibe: str, items: list, rating: str,
                    disliked_items: list = None):
        """记录用户对穿搭推荐的满意度反馈
        Args:
            disliked_items: 用户明确表示不满意的单品（当 rating 为"不满意"时）
                            未指定时默认 items 全部标记为不满意
        """
        memory = self.get_memory(session_id)
        from datetime import datetime
        entry = {
            "vibe": vibe,
            "items": items,
            "rating": rating,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        if rating == "不满意":
            entry["disliked_items"] = disliked_items if disliked_items else list(items)
        memory.setdefault("feedback", []).append(entry)
        self._save_memory(session_id, memory)

    def get_collections(self, session_id: str = "user_001") -> list:
        """获取收藏的穿搭方案列表"""
        memory = self.get_memory(session_id)
        return memory.get("collections", [])

    def add_collection(self, session_id: str, display_text: str, vibe: str,
                       items: list, image_url: str = "") -> int:
        """收藏一套穿搭方案，返回当前收藏总数。已存在的不会重复添加"""
        memory = self.get_memory(session_id)
        from datetime import datetime

        # 检查是否已收藏过（按单品列表去重）
        items_set = set(items)
        for c in memory.get("collections", []):
            if set(c.get("items", [])) == items_set:
                return len(memory["collections"])

        entry = {
            "display_text": display_text,
            "vibe": vibe,
            "items": items,
            "image_url": image_url,
            "timestamp": datetime.now().strftime("%m-%d %H:%M")
        }
        memory.setdefault("collections", []).append(entry)
        self._save_memory(session_id, memory)
        return len(memory["collections"])

    def remove_collection(self, session_id: str, index: int) -> bool:
        """删除指定索引的收藏"""
        memory = self.get_memory(session_id)
        cols = memory.get("collections", [])
        if 0 <= index < len(cols):
            cols.pop(index)
            self._save_memory(session_id, memory)
            return True
        return False

    def _merge_memory(self, old: dict, new: dict) -> dict:
        """合并新旧记忆，保留旧值，用新值补充"""
        result = deepcopy(self._empty_memory())
        for key, default_value in result.items():
            old_value = old.get(key)
            if isinstance(old_value, type(default_value)):
                result[key] = deepcopy(old_value)

        # user_profile：逐个字段更新，新值覆盖旧值
        if new.get("user_profile"):
            for k, v in new["user_profile"].items():
                if isinstance(v, str) and v.strip():
                    result["user_profile"][k] = v

        # style_preferences：追加不重复的
        if new.get("style_preferences"):
            existing = set(result.get("style_preferences", []))
            for s in new["style_preferences"]:
                if s not in existing:
                    result["style_preferences"].append(s)

        # color_item：每个子字段更新
        if new.get("color_item"):
            if not result.get("color_item"):
                result["color_item"] = {}
            for sub_key in ["liked_colors", "avoid_colors", "liked_items", "avoid_items"]:
                if new["color_item"].get(sub_key):
                    existing_set = set(result["color_item"].get(sub_key, []))
                    for item in new["color_item"][sub_key]:
                        if item not in existing_set:
                            result["color_item"].setdefault(sub_key, []).append(item)

        # occasion_weather：逐个字段更新
        if new.get("occasion_weather"):
            for k, v in new["occasion_weather"].items():
                if isinstance(v, str) and v.strip():
                    result["occasion_weather"][k] = v

        return result

    def format_for_prompt(self, session_id: str = "user_001") -> str:
        """将记忆格式化为可读文本，供系统提示词使用"""
        memory = self.get_memory(session_id)
        parts = []

        up = memory.get("user_profile", {})
        if up:
            desc = []
            mapping = {"性别": "性别", "年龄": "年龄", "身高": "身高", "体重": "体重",
                       "肤色": "肤色", "脸型": "脸型", "发色": "发色"}
            for k, v in up.items():
                label = mapping.get(k, k)
                desc.append(f"{label}={v}")
            parts.append("【用户画像】" + " ".join(desc))

        sp = memory.get("style_preferences", [])
        if sp:
            parts.append("【风格偏好】" + "、".join(sp))

        ci = memory.get("color_item", {})
        if ci:
            sub = []
            if ci.get("liked_colors"):
                sub.append("喜欢颜色=" + "、".join(ci["liked_colors"]))
            if ci.get("avoid_colors"):
                sub.append("回避颜色=" + "、".join(ci["avoid_colors"]))
            if ci.get("liked_items"):
                sub.append("喜欢单品=" + "、".join(ci["liked_items"]))
            if sub:
                parts.append("【颜色单品】" + " ".join(sub))

        ow = memory.get("occasion_weather", {})
        if ow:
            desc = [f"{k}={v}" for k, v in ow.items()]
            parts.append("【场合天气】" + " ".join(desc))

        # 历史反馈记录
        fb = memory.get("feedback", [])
        if fb:
            fb_lines = []
            # 频率建议：只统计 disliked_items（用户明确指认不满意的单品）
            from collections import Counter
            bad_vibes = Counter()
            bad_items = Counter()
            for entry in fb:
                if entry.get("rating") == "不满意":
                    v = entry.get("vibe", "")
                    if v:
                        bad_vibes[v] += 1
                    dis_items = entry.get("disliked_items") or entry.get("items", [])
                    for item in dis_items:
                        bad_items[item] += 1
            freq_hints = []
            for v, c in bad_vibes.most_common(2):
                if c >= 1:
                    freq_hints.append(f"{v}（{c}次不满意，可适当降低推荐频率）")
            for item, c in bad_items.most_common(3):
                if c >= 1:
                    freq_hints.append(f"{item}（{c}次不满意，可适当降低推荐频率）")
            if freq_hints:
                parts.append("【频率建议】" + " | ".join(freq_hints))

            for entry in fb[-5:]:
                items_text = "、".join(entry.get("items", []))
                if entry.get("disliked_items"):
                    dis_text = "（不满意的单品：" + "、".join(entry["disliked_items"]) + "）"
                else:
                    dis_text = ""
                fb_lines.append(f"{entry.get('rating','')}: {entry.get('vibe','')}（{items_text}）{dis_text}")
            if fb_lines:
                parts.append("【历史反馈】" + " | ".join(fb_lines))

        return " | ".join(parts) if parts else "暂无用户记忆"
