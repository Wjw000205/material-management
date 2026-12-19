from __future__ import annotations

import csv
import hashlib
import io
import math
import os
from pathlib import Path
import re
from typing import Any

from .repository import new_id, now

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_CELL_CHARS = 256 * 1024
MAX_COLUMNS = 32
MAX_IMPORT_ROWS = 5000
MAX_PARSE_ROWS = 100_000
PREVIEW_ROWS = 12
CHART_POINTS = 60
ALLOWED_EXTENSIONS = {".csv", ".tsv", ".txt"}
MISSING_NUMBERS = {"", "null", "na", "n/a"}
STORAGE_ROOT = Path(os.getenv("NEW_MATERIAL_UPLOAD_DIR",
                              Path(__file__).resolve().parents[1] / "storage" / "uploads"))
# csv's smaller default limit would reject valid cells before we can report their position.
csv.field_size_limit(MAX_UPLOAD_BYTES)


class UploadValidationError(ValueError):
    pass


def _safe_filename(filename: str) -> str:
    name = Path(filename.replace("\\", "/")).name.strip()
    if not name or name in {".", ".."}:
        raise UploadValidationError("文件名无效")
    cleaned = re.sub(r"[^0-9A-Za-z._\-\u4e00-\u9fff]+", "_", name)
    suffix = Path(cleaned).suffix
    return cleaned[:180 - len(suffix)] + suffix if len(cleaned) > 180 and len(suffix) <= 10 else cleaned[:180]


def _decode_text(content: bytes) -> tuple[str, str]:
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return content.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise UploadValidationError("文件编码无法识别，请转换为UTF-8或GB18030")


def _delimiter_for(value: str, suffix: str) -> str:
    if suffix == ".tsv":
        return "\t"
    if suffix == ".csv":
        return ","
    for sample in (value[:4096], value.partition("\n")[0][:4096]):
        try:
            return csv.Sniffer().sniff(sample, delimiters=",\t;|").delimiter
        except csv.Error:
            continue
    return ","


def _column_keys(headers):
    used = set()
    columns = []
    for index, raw in enumerate(headers, start=1):
        label = raw.strip() or f"字段{index}"
        base = re.sub(r"[^0-9A-Za-z_]+", "_", label[:60]).strip("_").lower() or f"column_{index}"
        key = base
        suffix = 2
        while key in used:
            key = f"{base}_{suffix}"
            suffix += 1
        used.add(key)
        columns.append({"key": key, "label": label[:80], "original_header": raw, "position": index})
    return columns


def number(value: Any) -> float | None:
    if value is None:
        return None
    value = str(value).strip()
    if re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?", value):
        value = value.replace(",", "")
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value):
        return None
    parsed = float(value)
    return parsed if math.isfinite(parsed) else None


def parse_rows(content, suffix):
    value, encoding = _decode_text(content)
    if "\x00" in value:
        raise UploadValidationError("文件含空字符，无法按文本表格解析")
    delimiter = _delimiter_for(value, suffix)
    reader = csv.reader(io.StringIO(value, newline=""), delimiter=delimiter, strict=True)
    header = None
    rows = []
    try:
        for raw in reader:
            if not raw:
                if header is not None and len(header) == 1:
                    raw = [""]
                else:
                    continue
            if header is None and len(raw) == 1 and not raw[0].strip():
                continue
            line = reader.line_num
            if len(raw) > MAX_COLUMNS:
                raise UploadValidationError(f"第{line}行第{MAX_COLUMNS + 1}列超过{MAX_COLUMNS}列限制")
            for col, cell in enumerate(raw, start=1):
                if len(cell) > MAX_CELL_CHARS:
                    raise UploadValidationError(f"第{line}行第{col}列超过{MAX_CELL_CHARS}字符限制")
            if header is None:
                header = raw
                continue
            if len(raw) != len(header):
                raise UploadValidationError(f"第{line}行有{len(raw)}列，表头要求{len(header)}列")
            if len(rows) == MAX_PARSE_ROWS:
                raise UploadValidationError(f"第{line}行超过{MAX_PARSE_ROWS}行解析限制")
            rows.append((line, raw))
    except csv.Error as error:
        raise UploadValidationError(f"第{reader.line_num}行CSV格式错误：{error}") from error
    if not header or not rows:
        raise UploadValidationError("文件至少需要一行表头和一行数据")
    return _column_keys(header), rows, encoding, delimiter


def _stats(values, total):
    return {
        "count": len(values), "missing_count": total - len(values),
        "min": min(values) if values else None, "max": max(values) if values else None,
        "mean": math.fsum(value / len(values) for value in values) if values else None,
    }


def prepare_material_upload(filename, content_type, content, metadata):
    original_name = _safe_filename(filename)
    suffix = Path(original_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise UploadValidationError("仅支持CSV、TSV和TXT测试数据文件")
    if not content:
        raise UploadValidationError("上传文件为空")
    if len(content) > MAX_UPLOAD_BYTES:
        raise UploadValidationError("单个文件不能超过10MB")

    columns, rows, encoding, delimiter = parse_rows(content, suffix)
    numeric = []
    for index, column in enumerate(columns):
        raw = [row[index].strip() for _, row in rows]
        values = [parsed for value in raw if (parsed := number(value)) is not None]
        # Explicit missing markers count as occupied cells, but not as text observations.
        observed = sum(value.casefold() not in MISSING_NUMBERS for value in raw)
        column["type"] = "number" if observed and len(values) / observed >= 0.65 else "text"
        column["non_empty"] = sum(bool(value) for value in raw)
        if column["type"] == "number":
            column["statistics"] = _stats(values, len(rows))
            numeric.append(index)

    x = columns[0]
    series = [index for index in numeric if index != 0] or numeric[:1]
    step = max(1, math.ceil((len(rows) - 1) / (CHART_POINTS - 1)))
    indices = list(range(0, len(rows), step))
    if indices[-1] != len(rows) - 1:
        indices.append(len(rows) - 1)
    sampled = [rows[index] for index in indices]

    numeric_x = 0 in numeric and 0 not in series
    # A missing coordinate between sampled points breaks every numerical trace.
    intervals = [range(start + 1, end) for start, end in zip(indices, indices[1:])]
    x_gaps = [numeric_x and any(number(rows[i][1][0]) is None for i in interval)
              for interval in intervals]
    chart_series = []
    for column_index in series:
        breaks = [False]
        for interval, x_gap in zip(intervals, x_gaps):
            breaks.append(x_gap or any(number(rows[i][1][column_index]) is None for i in interval))
        chart_series.append({
            "key": columns[column_index]["key"], "label": columns[column_index]["label"],
            "values": [number(row[column_index]) for _, row in sampled],
            "break_before": breaks,
        })
    upload_id = new_id("upl")
    return {
        "upload_id": upload_id, "module_key": "data-import", "original_name": original_name,
        "stored_name": f"{upload_id}{suffix}", "content_type": content_type or "text/plain",
        "size_bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(),
        "status": "parsed", "import_status": "pending", "created_at": now(),
        **metadata, "encoding": encoding, "delimiter": "TAB" if delimiter == "\t" else delimiter,
        "row_count": len(rows), "statistics_row_count": len(rows), "column_count": len(columns),
        "preview_row_count": min(PREVIEW_ROWS, len(rows)), "chart_row_count": len(sampled),
        "columns": columns, "parser": "material-delimited-v2", "truncated": len(rows) > PREVIEW_ROWS,
        "import_limit_error": (f"第{rows[MAX_IMPORT_ROWS][0]}行超过正式导入{MAX_IMPORT_ROWS}行限制"
                               if len(rows) > MAX_IMPORT_ROWS else None),
        "preview": [{column["key"]: row[i][:240] for i, column in enumerate(columns)}
                    for _, row in rows[:PREVIEW_ROWS]],
        "chart": {
            "type": "line" if series else "empty", "x_key": x["key"], "x_label": x["label"],
            "x_type": "number" if numeric_x else "category",
            "labels": [row[0][:80] or str(line) for line, row in sampled],
            "x_values": [number(row[0]) for _, row in sampled],
            "series": chart_series,
        },
    }


def map_import(content, upload, command):
    if hashlib.sha256(content).hexdigest() != upload["sha256"]:
        raise UploadValidationError("原文件校验摘要与上传记录不一致")
    columns, rows, _, _ = parse_rows(content, Path(upload["original_name"]).suffix.lower())
    if len(rows) > MAX_IMPORT_ROWS:
        raise UploadValidationError(f"第{rows[MAX_IMPORT_ROWS][0]}行超过正式导入{MAX_IMPORT_ROWS}行限制")
    positions = {row["key"]: row["position"] - 1 for row in columns}
    keys = [item.column for item in command.metrics]
    for key in [*keys, *([command.x_column] if command.x_column else [])]:
        if key not in positions:
            raise UploadValidationError(f"映射列不存在：{key}")
    results = []
    errors = []
    error_count = 0
    distributions = [[] for _ in keys]
    for line, row in rows:
        row_errors = []
        values = []
        for item in command.metrics:
            raw = row[positions[item.column]].strip()
            parsed = number(raw)
            value = parsed * item.factor + item.offset if parsed is not None else None
            if (value is None and (raw.casefold() not in MISSING_NUMBERS or item.required)) or (
                value is not None and not math.isfinite(value)
            ):
                row_errors.append(f"{item.column} 缺少有效数值或单位转换溢出")
            values.append(value)
        if row_errors:
            error_count += 1
            if len(errors) < 30:
                errors.append({"line": line, "issues": row_errors})
            continue
        if not any(value is not None for value in values):
            error_count += 1
            if len(errors) < 30:
                errors.append({"line": line, "issues": ["该行没有可导入的测试值"]})
            continue
        x_value = row[positions[command.x_column]] if command.x_column else str(line)
        results.append({"line": line, "x": x_value, "values": dict(zip(keys, values))})
        for distribution, value in zip(distributions, values):
            if value is not None:
                distribution.append(value)
    metrics = []
    for item, values in zip(command.metrics, distributions):
        if values:
            stats = _stats(values, len(results))
            metrics.append({"name": item.name, "unit": item.unit, "condition": item.condition,
                            "column": item.column, "value": stats["mean"], "aggregation": "mean",
                            "statistics": stats})
    return {"valid_rows": len(results), "error_rows": error_count, "errors": errors,
            "metrics": metrics, "rows": results}


def upload_storage_path(stored_name: str) -> Path:
    candidate = (STORAGE_ROOT / Path(stored_name).name).resolve()
    if candidate.parent != STORAGE_ROOT.resolve():
        raise UploadValidationError("文件路径无效")
    return candidate
