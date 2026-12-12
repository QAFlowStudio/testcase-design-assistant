#!/usr/bin/env python3
"""Convert a supported customer CSV/TSV/XLSX header row into a Template Profile."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from template_profile import profile_from_headers, validate_profile

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pkg": "http://schemas.openxmlformats.org/package/2006/relationships",
}
REQUIRED_KEYS = {"content", "expected"}


def _xlsx_first_sheet_headers(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        sheet = workbook.find("main:sheets/main:sheet", NS)
        if sheet is None:
            raise ValueError("workbook contains no worksheet")
        rel_id = sheet.attrib.get(f"{{{NS['rel']}}}id")
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next((item.attrib["Target"] for item in rels.findall("pkg:Relationship", NS)
                       if item.attrib.get("Id") == rel_id), None)
        if not target:
            raise ValueError("first worksheet relationship is missing")
        target = target.lstrip("/")
        sheet_path = target if target.startswith("xl/") else "xl/" + target
        root = ET.fromstring(archive.read(sheet_path))
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            strings = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in strings.findall("main:si", NS):
                shared.append("".join(node.text or "" for node in item.findall(".//main:t", NS)))
        row = root.find("main:sheetData/main:row", NS)
        if row is None:
            return []
        cells = {}
        for cell in row.findall("main:c", NS):
            ref = cell.attrib.get("r", "")
            match = re.match(r"([A-Z]+)", ref)
            if not match:
                continue
            col = 0
            for char in match.group(1):
                col = col * 26 + ord(char) - 64
            value = cell.find("main:v", NS)
            inline = cell.find("main:is", NS)
            if cell.attrib.get("t") == "s" and value is not None:
                text = shared[int(value.text or "0")]
            elif inline is not None:
                text = "".join(node.text or "" for node in inline.findall(".//main:t", NS))
            else:
                text = value.text if value is not None and value.text else ""
            cells[col] = text
        if not cells:
            return []
        return [str(cells.get(i, "")) for i in range(1, max(cells) + 1)]


def read_headers(path: Path) -> list[str]:
    suffix = path.suffix.lower()
    if suffix in {".csv", ".tsv"}:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            row = next(csv.reader(stream, delimiter="\t" if suffix == ".tsv" else ","), [])
        return [str(value) for value in row]
    if suffix == ".xlsx":
        return _xlsx_first_sheet_headers(path)
    raise ValueError("supported template formats are .csv, .tsv and .xlsx")


def adapt_headers(headers: list[str], aliases: dict[str, str] | None = None,
                  profile_id: str = "customer.upload") -> dict:
    normalized = [str(value).strip().lstrip("\ufeff") for value in headers]
    duplicates = sorted({value for value in normalized if value and normalized.count(value) > 1})
    profile = profile_from_headers(normalized, aliases, profile_id=profile_id)
    errors = validate_profile(profile)
    if duplicates:
        errors.append("duplicate source header names: " + ", ".join(duplicates))
    keys = {column.get("semantic_key") for column in profile.get("columns", [])}
    missing = sorted(REQUIRED_KEYS - keys)
    if missing:
        errors.append("missing required semantic keys: " + ", ".join(missing))
    unmapped = [
        {"column_index": index, "header": header, "semantic_key": profile["columns"][index - 1]["semantic_key"]}
        for index, header in enumerate(normalized, 1)
        if profile["columns"][index - 1]["semantic_key"].startswith("custom_")
    ]
    degraded = []
    if duplicates:
        degraded.append("duplicate source header names were found; resolve them before export")
    if unmapped:
        degraded.append("unrecognized columns are preserved as custom fields without invented values")
    if missing:
        degraded.append("required content/expected columns are missing; export is blocked")
    if errors:
        degraded.append("profile validation failed; no usable profile is emitted")
    return {
        "adapter_schema_version": 1,
        "ok": not errors,
        "profile": profile if not errors else None,
        "errors": errors,
        "duplicate_headers": duplicates,
        "unmapped_columns": unmapped,
        "missing_required_keys": missing,
        "degraded_notes": degraded,
        "fallback": "blocked" if errors else ("custom_columns_preserved" if unmapped else "none"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--aliases", type=Path, help="JSON object mapping source header aliases to canonical headers")
    parser.add_argument("--profile-id", default="customer.upload")
    args = parser.parse_args()
    try:
        aliases = json.loads(args.aliases.read_text(encoding="utf-8")) if args.aliases else {}
        if not isinstance(aliases, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in aliases.items()):
            raise ValueError("aliases must be a JSON object of string-to-string mappings")
        result = adapt_headers(read_headers(args.input), aliases, args.profile_id)
    except (OSError, ValueError, KeyError, IndexError, zipfile.BadZipFile, ET.ParseError, json.JSONDecodeError) as exc:
        result = {"adapter_schema_version": 1, "ok": False, "profile": None,
                  "errors": [str(exc)], "duplicate_headers": [], "unmapped_columns": [],
                  "missing_required_keys": [], "degraded_notes": ["template parsing failed; export is blocked"],
                  "fallback": "blocked"}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": result["ok"], "output": str(args.output), "errors": result["errors"]}, ensure_ascii=False))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

# rule_id: TEMPLATE_ADAPTER_IMPLEMENTATION

# rule_id: CUSTOMER_TEMPLATE_ADAPTER_IMPLEMENTATION
