"""
用户认证模块 —— 登录 / 注册 / 密码管理
存储方式：JSON 文件（与你项目里 chat_history 相同）
"""
import json
import hashlib
import os
import re
import bcrypt
from datetime import datetime
from storage_utils import atomic_json_dump, validate_session_id

AUTH_FILE = os.path.join(os.path.dirname(__file__), "auth_users.json")


def _hash_password(password: str) -> str:
    """使用带随机盐的 bcrypt 哈希密码。"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, stored_hash: str) -> tuple[bool, bool]:
    """返回 (是否匹配, 是否为需迁移的旧 SHA-256 格式)。"""
    if stored_hash.startswith("$2"):
        try:
            return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")), False
        except ValueError:
            return False, False
    if re.fullmatch(r"[0-9a-f]{64}", stored_hash or ""):
        legacy = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return legacy == stored_hash, True
    return False, False


def _load_users() -> dict:
    """读取所有用户"""
    if not os.path.exists(AUTH_FILE):
        return {}
    try:
        with open(AUTH_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def _save_users(users: dict):
    """保存用户数据"""
    atomic_json_dump(users, AUTH_FILE, ensure_ascii=False, indent=2)


def register(username: str, password: str) -> tuple[bool, str]:
    """注册新用户。
    返回 (成功?, 消息)
    """
    username = username.strip()
    if not username or not password:
        return False, "用户名和密码不能为空"
    try:
        validate_session_id(username)
    except ValueError as exc:
        return False, str(exc)
    if len(password) < 8:
        return False, "密码至少 8 个字符"

    users = _load_users()
    if username in users:
        return False, "用户名已存在"

    users[username] = {
        "password_hash": _hash_password(password),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    _save_users(users)
    return True, "注册成功！"


def login(username: str, password: str) -> tuple[bool, str]:
    """用户登录。
    返回 (成功?, 消息)
    """
    username = username.strip()
    try:
        validate_session_id(username)
    except ValueError:
        return False, "用户名或密码错误"
    users = _load_users()
    if username not in users:
        return False, "用户名或密码错误"
    matches, legacy_hash = _verify_password(password, users[username].get("password_hash", ""))
    if not matches:
        return False, "用户名或密码错误"
    if legacy_hash:
        users[username]["password_hash"] = _hash_password(password)
        _save_users(users)
    return True, "登录成功"


def list_users() -> list[str]:
    """返回所有用户名（管理用）"""
    return list(_load_users().keys())


def delete_user(username: str) -> bool:
    """删除用户"""
    users = _load_users()
    if username not in users:
        return False
    del users[username]
    _save_users(users)
    return True
