from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class ParsedDocument:
    file_path: Path
    doc_type: str
    content: str
    metadata: dict = field(default_factory=dict)
    sections: list = field(default_factory=list)


PDF_EXTENSIONS = {".pdf"}
XLSX_EXTENSIONS = {".xlsx"}
CSV_EXTENSIONS = {".csv"}
MARKDOWN_EXTENSIONS = {".md", ".txt"}


def parse_file(file_path: Path) -> Optional[ParsedDocument]:
    if not file_path.exists():
        return None
    suffix = file_path.suffix.lower()
    if suffix in PDF_EXTENSIONS:
        return _parse_pdf(file_path)
    elif suffix in XLSX_EXTENSIONS:
        return _parse_xlsx(file_path)
    elif suffix in CSV_EXTENSIONS:
        return _parse_csv(file_path)
    elif suffix in MARKDOWN_EXTENSIONS:
        return _parse_markdown(file_path)
    return None


def _parse_pdf(file_path: Path) -> ParsedDocument:
    import fitz
    doc = fitz.open(str(file_path))
    content_parts = []
    sections = []
    for page_num, page in enumerate(doc, 1):
        text = page.get_text()
        content_parts.append(text)
        sections.append({"page": page_num, "text": text})
    doc.close()

    return ParsedDocument(
        file_path=file_path,
        doc_type=_infer_doc_type(file_path.name),
        content="\n\n".join(content_parts),
        metadata={
            "filename": file_path.name,
            "total_pages": len(sections),
            "format": "pdf",
        },
        sections=sections,
    )


def _parse_xlsx(file_path: Path) -> ParsedDocument:
    import pandas as pd
    xl = pd.ExcelFile(file_path)
    content_parts = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        content_parts.append(f"=== Sheet: {sheet} ===\n{df.to_markdown(index=False)}")
    return ParsedDocument(
        file_path=file_path,
        doc_type=_infer_doc_type(file_path.name),
        content="\n\n".join(content_parts),
        metadata={"filename": file_path.name, "format": "xlsx", "sheets": xl.sheet_names},
    )


def _parse_csv(file_path: Path) -> ParsedDocument:
    import pandas as pd
    df = pd.read_csv(file_path)
    return ParsedDocument(
        file_path=file_path,
        doc_type=_infer_doc_type(file_path.name),
        content=df.to_markdown(index=False),
        metadata={"filename": file_path.name, "format": "csv", "rows": len(df), "columns": list(df.columns)},
    )


def _parse_markdown(file_path: Path) -> ParsedDocument:
    content = file_path.read_text(encoding="utf-8")
    return ParsedDocument(
        file_path=file_path,
        doc_type=_infer_doc_type(file_path.name),
        content=content,
        metadata={"filename": file_path.name, "format": "markdown"},
    )


def _infer_doc_type(filename: str) -> str:
    name_lower = filename.lower()
    if "policy" in name_lower:
        return "policy"
    elif "etra" in name_lower or "report" in name_lower:
        return "risk_report"
    elif "register" in name_lower:
        return "risk_register"
    elif "control" in name_lower:
        return "control_results"
    elif "vendor" in name_lower or "sla" in name_lower:
        return "vendor_sla"
    return "unknown"
