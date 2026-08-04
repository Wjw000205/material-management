from __future__ import annotations

import csv
from datetime import datetime
import hashlib
import io
import math
import os
from pathlib import Path
import re
import uuid
from typing import Any


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".csv", ".tsv", ".txt"}
STORAGE_ROOT = Path(
    os.getenv(
        "NEW_MATERIAL_UPLOAD_DIR",
        Path(__file__).resolve().parents[1] / "storage" / "uploads",
    )
)


class UploadValidationError(ValueError):
    pass


def _safe_filename(filename: str) -> str:
    name = Path(filename or "").name.strip()
    if not name or name in {".", ".."}:
        raise UploadValidationError("文件名无效")
    return re.sub(r"[^0-9A-Za-z._\-\u4e00-\u9fff]+", "_", name)[:180]


def _decode_text(content: bytes) -> tuple[str, str]:
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return content.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise UploadValidationError("文件编码无法识别，请转换为UTF-8或GB18030")


def _delimiter_for(text_value: str, suffix: str) -> str:
    if suffix == ".tsv":
        return "\t"
    try:
        return csv.Sniffer().sniff(text_value[:4096], delimiters=",\t;|").delimiter
    except csv.Error:
        return ","


def _column_keys(headers: list[str]) -> list[dict[str, str]]:
    seen: dict[str, int] = {}
    columns: list[dict[str, str]] = []
    for index, raw_header in enumerate(headers[:32]):
        label = (raw_header or f"字段{index + 1}").strip()[:80]
        base = re.sub(r"[^0-9A-Za-z_]+", "_", label).strip("_").lower() or f"column_{index + 1}"
        seen[base] = seen.get(base, 0) + 1
        key = base if seen[base] == 1 else f"{base}_{seen[base]}"
        columns.append({"key": key, "label": label})
    return columns


def _number(value: Any) -> float | None:
    text_value = str(value or "").strip().replace(",", "")
    if not text_value:
        return None
    if text_value.endswith("%"):
        text_value = text_value[:-1]
    try:
        number = float(text_value)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _parse_delimited(content: bytes, suffix: str) -> dict[str, Any]:
    text_value, encoding = _decode_text(content)
    delimiter = _delimiter_for(text_value, suffix)
    reader = csv.reader(io.StringIO(text_value), delimiter=delimiter)
    raw_rows = [[cell.strip()[:240] for cell in row] for row in reader if any(cell.strip() for cell in row)]
    if len(raw_rows) < 2:
        raise UploadValidationError("文件至少需要一行表头和一行数据")

    columns = _column_keys(raw_rows[0])
    if not columns:
        raise UploadValidationError("未识别到有效字段")

    values: list[dict[str, str]] = []
    for raw_row in raw_rows[1:5001]:
        values.append({
            column["key"]: (raw_row[index] if index < len(raw_row) else "")
            for index, column in enumerate(columns)
        })

    for column in columns:
        source = [row[column["key"]] for row in values if row[column["key"]] != ""]
        numeric = [_number(value) for value in source]
        numeric_count = sum(value is not None for value in numeric)
        column["type"] = "number" if source and numeric_count / len(source) >= 0.65 else "text"
        column["non_empty"] = len(source)

    numeric_columns = [column for column in columns if column["type"] == "number"]
    first_column = columns[0]
    x_column = numeric_columns[0] if len(numeric_columns) >= 2 and first_column["type"] == "number" else first_column
    series_columns = [column for column in numeric_columns if column["key"] != x_column["key"]][:3]
    if not series_columns and numeric_columns:
        series_columns = numeric_columns[:1]

    chart_rows = values[:60]
    chart = {
        "type": "line" if series_columns else "empty",
        "x_key": x_column["key"],
        "x_label": x_column["label"],
        "labels": [row.get(x_column["key"]) or str(index + 1) for index, row in enumerate(chart_rows)],
        "series": [
            {
                "key": column["key"],
                "label": column["label"],
                "values": [_number(row.get(column["key"])) for row in chart_rows],
            }
            for column in series_columns
        ],
    }
    return {
        "encoding": encoding,
        "delimiter": "TAB" if delimiter == "\t" else delimiter,
        "row_count": len(values),
        "column_count": len(columns),
        "columns": columns,
        "preview": values[:12],
        "chart": chart,
        "parser": "material-delimited-v1",
        "truncated": len(raw_rows) - 1 > 5000,
    }


def prepare_material_upload(
    filename: str,
    content_type: str | None,
    content: bytes,
    metadata: dict[str, str],
) -> dict[str, Any]:
    original_name = _safe_filename(filename)
    suffix = Path(original_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise UploadValidationError("仅支持CSV、TSV和TXT测试数据文件")
    if not content:
        raise UploadValidationError("上传文件为空")
    if len(content) > MAX_UPLOAD_BYTES:
        raise UploadValidationError("单个文件不能超过10MB")

    parsed = _parse_delimited(content, suffix)
    upload_id = f"upl_{uuid.uuid4().hex[:16]}"
    stored_name = f"{upload_id}{suffix}"
    digest = hashlib.sha256(content).hexdigest()
    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    (STORAGE_ROOT / stored_name).write_bytes(content)

    return {
        "upload_id": upload_id,
        "module_key": "data-import",
        "original_name": original_name,
        "stored_name": stored_name,
        "content_type": content_type or "text/plain",
        "size_bytes": len(content),
        "sha256": digest,
        "status": "parsed",
        "material_object_id": metadata.get("material_object_id", "").strip()[:80],
        "sample_id": metadata.get("sample_id", "").strip()[:80],
        "instrument": metadata.get("instrument", "").strip()[:120],
        "data_type": metadata.get("data_type", "通用测试数据").strip()[:80] or "通用测试数据",
        "created_at": datetime.now().isoformat(sep=" ", timespec="seconds"),
        **parsed,
    }


def upload_storage_path(stored_name: str) -> Path:
    candidate = (STORAGE_ROOT / Path(stored_name).name).resolve()
    root = STORAGE_ROOT.resolve()
    if candidate.parent != root:
        raise UploadValidationError("文件路径无效")
    return candidate

