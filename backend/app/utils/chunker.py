from __future__ import annotations
import re
import unicodedata
from typing import List
from app.utils import logging as log_utils

MAX_CHUNK_TOKENS = 512
OVERLAP_TOKENS = 50
MIN_CHUNK_LENGTH = 30

logger = log_utils.get_agent_logger("Chunker")


def chunk_text(content: str, source_type: str) -> List[str]:
    logger.info(f"Chunker started: {len(content)} characters input, source_type={source_type}")

    if not content or len(content.strip()) == 0:
        logger.warning("Empty content received; no chunks generated.")
        return []

    if source_type == "email":
        chunks = _chunk_email(content)
    elif source_type == "meeting":
        chunks = _chunk_meeting_notes(content)
    elif source_type == "chat":
        chunks = _chunk_chat(content)
    else:
        logger.info(f"Unknown source_type {source_type}, using sentence-based splitter fallback.")
        chunks = _split_by_sentences(content, MAX_CHUNK_TOKENS)

    cleaned = []
    for c in chunks:
        c = _clean(c)
        if _count_tokens(c) < MIN_CHUNK_LENGTH:
            logger.warning(f"Discarded short chunk ({len(c)} chars): '{c[:40]}...'")
            continue
        cleaned.append(c)

    logger.info(f"Chunking finished: produced {len(cleaned)} chunks.")
    return cleaned


def _chunk_email(body: str) -> List[str]:
    parts = re.split(r"\n\n+", body.strip())
    chunks = []
    for i, part in enumerate(parts):
        chunks.append(_clean(part))
    if len(re.findall(r"^From:", body, flags=re.MULTILINE)) > 1:
        logger.warning("Detected email thread (multiple 'From:' blocks) – potential noise in chunks.")
    return chunks


def _chunk_meeting_notes(notes_text: str) -> List[str]:
    markers = re.split(r"(?=Action:|Decision:|•|\*|- )", notes_text)
    chunks = [m.strip() for m in markers if m.strip()]
    action_items = len([m for m in chunks if m.lower().startswith("action:")])
    logger.info(f"Identified {action_items} potential action items in meeting notes.")
    return chunks


def _chunk_chat(message: str) -> List[str]:
    # Single message = single chunk (for chat transcripts this would be combined separately)
    return [message.strip()]


def _split_by_sentences(text: str, max_tokens: int) -> List[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks = []
    current = []
    token_count = 0

    for sent in sentences:
        tokens = _count_tokens(sent)
        if token_count + tokens > max_tokens:
            chunks.append(" ".join(current))
            current = current[-OVERLAP_TOKENS // 5:]  # approximate word overlap
            token_count = sum(_count_tokens(w) for w in current)
        current.append(sent)
        token_count += tokens

    if current:
        chunks.append(" ".join(current))
    return chunks


def _count_tokens(text: str) -> int:
    return int(len(text.split()) * 1.3)


def _clean(chunk: str) -> str:
    text = unicodedata.normalize("NFKC", chunk).strip()
    text = re.sub(r"\s+", " ", text)
    return text