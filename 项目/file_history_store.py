import json
from typing import Sequence, Optional, Callable
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict, AIMessage
import config_data as config
from storage_utils import atomic_json_dump, safe_user_file


def get_history(session_id, compress_fn: Optional[Callable] = None):
    return FileChatMessageHistory(
        session_id, config.chat_history_directory, compress_fn=compress_fn
    )


class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id, storage_path, compress_fn: Optional[Callable] = None):
        self.session_id = session_id
        self.storage_path = storage_path
        self.compress_fn = compress_fn          # 压缩函数：接收一轮对话消息，返回一句话摘要
        self.file_path = safe_user_file(self.storage_path, self.session_id)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        if self.compress_fn and messages:
            # 用压缩函数将本轮对话提取为关键词句摘要
            compressed_text = self.compress_fn(messages)
            new_entry = AIMessage(content=f"[历史摘要] {compressed_text}")
            new_messages_to_store = [new_entry]
        else:
            new_messages_to_store = list(messages)

        all_messages = list(self.messages)
        all_messages.extend(new_messages_to_store)

        new_messages = [message_to_dict(message) for message in all_messages]
        atomic_json_dump(new_messages, self.file_path)

    @property
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        atomic_json_dump([], self.file_path)
