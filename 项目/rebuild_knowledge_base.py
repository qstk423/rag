"""Build a clean, reproducible Chroma knowledge base from project TXT files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

import config_data as config


HEADING_PATTERN = re.compile(
    r"^(?:#{1,6}\s+.+|[一二三四五六七八九十]+、.+|\d+\.\d+\s+.+|\d+\.\s{2,}.+)$"
)
RTF_MARKERS = ("{\\rtf", "\\cocoartf", "\\uc0\\u")


def normalize_text(text: str) -> str:
    """Normalize Unicode and whitespace while preserving paragraph boundaries."""
    normalized = unicodedata.normalize("NFKC", text or "")
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    lines = [line.rstrip() for line in normalized.splitlines()]
    normalized = "\n".join(lines)
    normalized = re.sub(r"\n[ \t]+\n", "\n\n", normalized)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized.strip()


def is_rtf_source(text: str) -> bool:
    probe = (text or "").lstrip()[:1000]
    return any(marker in probe for marker in RTF_MARKERS)


def _section_blocks(text: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if HEADING_PATTERN.match(stripped) and current:
            block = "\n".join(current).strip()
            if block:
                blocks.append(block)
            current = [stripped]
        else:
            current.append(line)
    final_block = "\n".join(current).strip()
    if final_block:
        blocks.append(final_block)
    return blocks


def split_document(
    text: str,
    *,
    target_chars: int = 480,
    max_chars: int = 720,
    overlap_chars: int = 80,
) -> list[str]:
    """Split around document sections, then pack small neighboring sections."""
    clean_text = normalize_text(text)
    if not clean_text or is_rtf_source(clean_text):
        return []

    long_splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_chars,
        chunk_overlap=overlap_chars,
        separators=["\n\n", "\n", "。", "；", "，", " "],
        keep_separator=True,
    )
    atomic_blocks: list[str] = []
    for block in _section_blocks(clean_text):
        if len(block) > max_chars:
            atomic_blocks.extend(long_splitter.split_text(block))
        else:
            atomic_blocks.append(block)

    chunks: list[str] = []
    buffer = ""
    for block in atomic_blocks:
        proposed = f"{buffer}\n\n{block}".strip() if buffer else block
        if buffer and len(proposed) > max_chars and len(buffer) >= target_chars // 2:
            chunks.append(buffer.strip())
            buffer = block
        else:
            buffer = proposed
        if len(buffer) >= target_chars:
            chunks.append(buffer.strip())
            buffer = ""
    if buffer:
        if chunks and len(buffer) < 80 and len(chunks[-1]) + len(buffer) + 2 <= max_chars:
            chunks[-1] = f"{chunks[-1]}\n\n{buffer}".strip()
        else:
            chunks.append(buffer.strip())

    return [chunk for chunk in chunks if len(re.sub(r"\s+", "", chunk)) >= 20]


def first_heading(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if HEADING_PATTERN.match(stripped):
            return re.sub(r"^#{1,6}\s*", "", stripped)[:120]
    return "全文概要"


def collect_documents(data_dir: Path) -> tuple[list[str], list[dict], dict]:
    texts: list[str] = []
    metadatas: list[dict] = []
    ids: list[str] = []
    rejected: list[dict] = []
    duplicate_count = 0
    seen_hashes: set[str] = set()
    source_counts: Counter[str] = Counter()

    for path in sorted(data_dir.glob("*.txt")):
        try:
            raw_text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            rejected.append({"source": path.name, "reason": "not_utf8"})
            continue
        clean_text = normalize_text(raw_text)
        if is_rtf_source(clean_text):
            rejected.append({"source": path.name, "reason": "rtf_source"})
            continue

        for chunk_index, chunk in enumerate(split_document(clean_text)):
            content_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()
            if content_hash in seen_hashes:
                duplicate_count += 1
                continue
            seen_hashes.add(content_hash)
            texts.append(chunk)
            ids.append(content_hash)
            source_counts[path.name] += 1
            metadatas.append(
                {
                    "source": path.name,
                    "title": path.stem,
                    "section": first_heading(chunk),
                    "chunk_index": chunk_index,
                    "content_hash": content_hash,
                    "operator": "rebuild-v2",
                    "quality_version": "v2",
                }
            )

    lengths = [len(text) for text in texts]
    report = {
        "schema_version": 1,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "source_directory": str(data_dir.resolve()),
        "source_files": len(list(data_dir.glob("*.txt"))),
        "accepted_sources": len(source_counts),
        "chunks": len(texts),
        "duplicate_chunks_removed": duplicate_count,
        "rejected_sources": rejected,
        "chunk_chars": {
            "min": min(lengths) if lengths else 0,
            "max": max(lengths) if lengths else 0,
            "average": round(sum(lengths) / len(lengths), 1) if lengths else 0,
        },
        "chunks_by_source": dict(sorted(source_counts.items())),
    }
    report["ids"] = ids
    return texts, metadatas, report


def build_database(data_dir: Path, output_dir: Path, report_path: Path, md5_path: Path) -> dict:
    if output_dir.exists():
        raise FileExistsError(f"输出目录已经存在：{output_dir}")

    texts, metadatas, report = collect_documents(data_dir)
    ids = report.pop("ids")
    if not texts:
        raise RuntimeError("没有找到可用于重建的有效 TXT 内容")

    output_dir.mkdir(parents=True)
    store = Chroma(
        collection_name=config.collection_name,
        embedding_function=DashScopeEmbeddings(model=config.embedding_model),
        persist_directory=str(output_dir),
    )
    batch_size = 24
    for start in range(0, len(texts), batch_size):
        end = start + batch_size
        store.add_texts(
            texts=texts[start:end],
            metadatas=metadatas[start:end],
            ids=ids[start:end],
        )

    report["database_directory"] = str(output_dir.resolve())
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    document_hashes = []
    for path in sorted(data_dir.glob("*.txt")):
        clean_text = normalize_text(path.read_text(encoding="utf-8"))
        if clean_text and not is_rtf_source(clean_text):
            document_hashes.append(hashlib.md5(clean_text.encode("utf-8")).hexdigest())
    md5_path.write_text("\n".join(document_hashes) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--md5-output", type=Path, required=True)
    args = parser.parse_args()
    report = build_database(args.data_dir, args.output_dir, args.report, args.md5_output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
