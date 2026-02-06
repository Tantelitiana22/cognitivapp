from __future__ import annotations

import os
from pathlib import Path
from typing import Dict

import markdown as md

# Use environment variable or fallback to /app/src/outputs for Docker
OUTPUT_DIR = Path(os.getenv("OUTPUTS_DIR", "/app/src/outputs"))


def _ensure_output_dir() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def publish_content(title: str, content: str, format: str) -> Dict[str, str]:
    if format not in {"markdown", "pdf"}:
        raise ValueError("format must be 'markdown' or 'pdf'")

    output_dir = _ensure_output_dir()
    safe_title = "_".join(title.strip().split()).lower()

    if format == "markdown":
        path = output_dir / f"{safe_title}.md"
        path.write_text(content, encoding="utf-8")
        return {"path": str(path), "format": "markdown"}

    html = md.markdown(content)
    path = output_dir / f"{safe_title}.pdf"

    try:
        from weasyprint import HTML  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise ValueError(
            "PDF generation requires 'weasyprint'. Install it and its system deps."
        ) from exc

    HTML(string=html).write_pdf(str(path))
    return {"path": str(path), "format": "pdf"}
