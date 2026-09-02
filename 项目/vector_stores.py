from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
import config_data as config
import math
import re


class VectorStoreService(object):
    def __init__(self, embedding):
        """
        :param embedding: 嵌入模型的传入
        """
        self.embedding = embedding

        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory,
        )

    def get_retriever(self):
        """返回带质量门控的 Runnable 检索器。"""
        return RunnableLambda(self.search)

    @staticmethod
    def _normalized_content(text: str) -> str:
        return re.sub(r"\s+", "", text or "").casefold()

    @classmethod
    def _is_usable_document(cls, document: Document) -> bool:
        """过滤测试短句、空内容和误上传的 RTF 源码。"""
        content = document.page_content or ""
        normalized = cls._normalized_content(content)
        if len(normalized) < config.retriever_min_content_chars:
            return False
        if content.lstrip().startswith("{\\rtf"):
            return False
        return True

    def search(self, query: str) -> list[Document]:
        """候选召回后执行相关度过滤、内容质量检查和精确去重。"""
        if not query or not query.strip():
            return []

        distance_results = self.vector_store.similarity_search_with_score(
            query,
            k=config.retriever_fetch_k,
        )
        candidates = [
            (document, 1.0 - float(distance) / math.sqrt(2.0))
            for document, distance in distance_results
        ]
        selected: list[Document] = []
        seen_content: set[str] = set()

        for document, score in candidates:
            if score < config.retriever_score_threshold:
                continue
            if not self._is_usable_document(document):
                continue

            normalized = self._normalized_content(document.page_content)
            if normalized in seen_content:
                continue
            seen_content.add(normalized)

            document.metadata = dict(document.metadata)
            document.metadata["retrieval_score"] = round(float(score), 4)
            selected.append(document)
            if len(selected) >= config.retriever_top_k:
                break

        return selected


if __name__ == '__main__':
    from langchain_community.embeddings import DashScopeEmbeddings
    retriever = VectorStoreService(DashScopeEmbeddings(model="text-embedding-v4")).get_retriever()

    res = retriever.invoke("我的体重180斤,尺码推荐")
    print(res)
