import re
import uuid
from typing import List, Optional
from dataclasses import dataclass, field

from app.config import get_settings
from app.rag.parser import ParsedDocument


@dataclass
class Chunk:
    chunk_id: str
    document: str
    doc_type: str
    content: str
    embedding: Optional[list[float]] = None
    business_unit: Optional[str] = None
    section: Optional[str] = None
    page: Optional[int] = None
    quarter: Optional[str] = None
    embedding_model: Optional[str] = None
    ingested_at: Optional[str] = None
    checksum: Optional[str] = None

    def to_metadata(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "document": self.document,
            "doc_type": self.doc_type,
            "business_unit": self.business_unit or "",
            "section": self.section or "",
            "page": self.page or 0,
            "quarter": self.quarter or "",
            "embedding_model": self.embedding_model or "",
        }


def chunk_document(parsed: ParsedDocument) -> List[Chunk]:
    settings = get_settings()
    doc_type = parsed.doc_type

    if doc_type == "policy":
        return _chunk_policy(parsed, settings)
    elif doc_type in ("risk_report",):
        return _chunk_report(parsed, settings)
    else:
        return _chunk_generic(parsed, settings)


def _chunk_policy(parsed: ParsedDocument, settings) -> List[Chunk]:
    sections = _split_by_headings(parsed.content)
    chunks = []
    chunk_id_prefix = str(uuid.uuid4())[:8]

    for i, section in enumerate(sections):
        sub_chunks = _sliding_window(section["content"], settings.chunk_size, settings.chunk_overlap)
        for j, sub in enumerate(sub_chunks):
            chunks.append(Chunk(
                chunk_id=f"{chunk_id_prefix}_{i}_{j}",
                document=parsed.file_path.name,
                doc_type=parsed.doc_type,
                content=sub,
                section=section.get("heading", ""),
                business_unit=_extract_business_unit(parsed.file_path.name),
                quarter=_extract_quarter(parsed.file_path.name),
            ))
    return chunks


def _chunk_report(parsed: ParsedDocument, settings) -> List[Chunk]:
    sections = _split_by_headings(parsed.content)
    chunks = []
    chunk_id_prefix = str(uuid.uuid4())[:8]

    for i, section in enumerate(sections):
        sub_chunks = _sliding_window(section["content"], settings.chunk_size, settings.chunk_overlap)
        for j, sub in enumerate(sub_chunks):
            page_num = parsed.sections[i]["page"] if i < len(parsed.sections) else 0
            chunks.append(Chunk(
                chunk_id=f"{chunk_id_prefix}_{i}_{j}",
                document=parsed.file_path.name,
                doc_type=parsed.doc_type,
                content=sub,
                section=section.get("heading", ""),
                page=page_num,
                business_unit=_extract_business_unit(parsed.file_path.name),
                quarter=_extract_quarter(parsed.file_path.name),
            ))
    return chunks


def _chunk_generic(parsed: ParsedDocument, settings) -> List[Chunk]:
    words = parsed.content.split()
    sub_chunks = _sliding_window_words(words, settings.chunk_size, settings.chunk_overlap)
    chunks = []
    chunk_id_prefix = str(uuid.uuid4())[:8]
    for j, sub in enumerate(sub_chunks):
        chunks.append(Chunk(
            chunk_id=f"{chunk_id_prefix}_{j}",
            document=parsed.file_path.name,
            doc_type=parsed.doc_type,
            content=sub,
            business_unit=_extract_business_unit(parsed.file_path.name),
            quarter=_extract_quarter(parsed.file_path.name),
        ))
    return chunks


def _split_by_headings(content: str) -> List[dict]:
    heading_pattern = re.compile(r"^(#{1,4})\s+(.+)$", re.MULTILINE)
    matches = list(heading_pattern.finditer(content))

    if not matches:
        return [{"heading": "", "content": content}]

    sections = []
    for i, match in enumerate(matches):
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        body = content[start + len(match.group(0)):end].strip()
        sections.append({"heading": match.group(2).strip(), "content": body})

    preamble = content[:matches[0].start()].strip()
    if preamble:
        sections.insert(0, {"heading": "", "content": preamble})

    return sections


def _sliding_window(text: str, chunk_size: int, overlap: int) -> List[str]:
    words = text.split()
    return _sliding_window_words(words, chunk_size, overlap)


def _sliding_window_words(words: List[str], chunk_size: int, overlap: int) -> List[str]:
    if not words:
        return []
    chunks = []
    step = max(1, chunk_size - overlap)
    for i in range(0, len(words), step):
        window = words[i:i + chunk_size]
        if not window:
            break
        chunks.append(" ".join(window))
    return chunks


def _extract_business_unit(filename: str) -> Optional[str]:
    name_lower = filename.lower()
    if "technology" in name_lower:
        return "Technology"
    if "vendor" in name_lower:
        return "Third-Party Technology"
    if "access" in name_lower:
        return "Technology"
    if "incident" in name_lower:
        return "Technology"
    return None


def _extract_quarter(filename: str) -> Optional[str]:
    m = re.search(r"(q[1-4][_-]?\d{4})", filename, re.IGNORECASE)
    if m:
        q = m.group(0).upper().replace("_", "-").replace(" ", "-")
        return q
    m = re.search(r"(\d{4})[-_]?(q[1-4])", filename, re.IGNORECASE)
    if m:
        return f"{m.group(2).upper()}-{m.group(1)}"
    return None
