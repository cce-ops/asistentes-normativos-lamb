"""Conversión de archivos a Markdown — portada de app.py (MarkItDown).

Formatos soportados (sin APIs ni claves): PDF, DOCX, PPTX, XLSX, CSV, TXT, MD, HTML.
Límite 50 MB. No se soportan .doc/.xls legacy ni imágenes sueltas (sin LLM
solo devolverían metadatos).
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Any

SUPPORTED = ["pdf", "docx", "pptx", "xlsx", "csv", "txt", "md", "html", "htm"]
MAX_MB = 50
MAX_BYTES = MAX_MB * 1024 * 1024
MAX_PREVIEW_CHARS = 50_000

_converter = None


def sanear_nombre(nombre: str, fallback: str = "documento") -> str:
    """Limpia el stem para usarlo como nombre de descarga."""
    limpio = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", nombre)
    limpio = re.sub(r"\s+", " ", limpio).strip().strip(".")
    return limpio[:100] or fallback


def get_converter():
    """MarkItDown con extras pdf/docx/pptx/xlsx (se crea una sola vez)."""
    global _converter
    if _converter is None:
        from markitdown import MarkItDown
        _converter = MarkItDown()
    return _converter


def convertir(nombre: str, data: bytes) -> dict[str, Any]:
    """Convierte un archivo a Markdown y devuelve texto + métricas + vista previa."""
    size = len(data)
    if size > MAX_BYTES:
        raise ValueError(f"Archivo demasiado grande ({size/1024/1024:.1f} MB). Máximo {MAX_MB} MB.")

    ext = Path(nombre).suffix.lower().lstrip(".")
    if ext not in SUPPORTED:
        raise ValueError(f"Formato no soportado: .{ext}. Usa: {', '.join(SUPPORTED)}.")

    suffix = f".{ext}"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(data)
        tmp_path = tmp.name

    try:
        result = get_converter().convert(tmp_path)
        md_text = result.text_content or ""
    except Exception:
        # Mensaje genérico: no exponer rutas /tmp ni trazas internas.
        raise ValueError(
            "No se pudo convertir el archivo. Prueba con otro formato "
            "o revisa si es un PDF escaneado sin texto."
        ) from None
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

    chars = len(md_text)
    words = len(md_text.split())
    lines = md_text.count("\n") + 1
    truncado = chars > MAX_PREVIEW_CHARS

    return {
        "text": md_text,
        "chars": chars, "words": words, "lines": lines,
        "vacio": not bool(md_text.strip()),
        "truncado": truncado,
        "maxPreview": MAX_PREVIEW_CHARS,
        "preview": md_text[:MAX_PREVIEW_CHARS],
        "downloadName": f"{sanear_nombre(Path(nombre).stem)}.md",
        "nombre": nombre,
    }
