"""本地存储共用工具。"""
import json
import os
import re
import tempfile


SESSION_ID_PATTERN = re.compile(r"^[\w\-一-鿿]{2,32}$", re.UNICODE)


def validate_session_id(session_id: str) -> str:
    """确保用户标识只能是安全的本地文件名。"""
    if not isinstance(session_id, str) or not SESSION_ID_PATTERN.fullmatch(session_id):
        raise ValueError("用户名只能包含 2-32 个中文、字母、数字、下划线或连字符")
    return session_id


def safe_user_file(storage_path: str, session_id: str) -> str:
    """构造并校验用户数据文件路径。"""
    validate_session_id(session_id)
    base = os.path.abspath(storage_path)
    candidate = os.path.abspath(os.path.join(base, session_id))
    if os.path.commonpath([base, candidate]) != base:
        raise ValueError("非法的用户数据路径")
    return candidate


def atomic_json_dump(data, filepath: str, *, ensure_ascii: bool = False, indent=None) -> None:
    """先写临时文件再原子替换，避免中途中断破坏 JSON。"""
    directory = os.path.dirname(os.path.abspath(filepath))
    os.makedirs(directory, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix=".tmp-", dir=directory, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=ensure_ascii, indent=indent)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, filepath)
    except Exception:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass
        raise
