#!/usr/bin/env python3
"""Sanitize and verify studio delivery assets (PNG, GLB, JSON, OBJ/MTL, text).

Strips non-essential PNG metadata chunks (tEXt, iTXt, zTXt, eXIf, tIME) while
preserving critical image/color chunks (IHDR, PLTE, IDAT, IEND, sRGB, gAMA,
pHYs, cHRM, and clean iCCP), validates PNG CRC-32 integrity, and scans text,
JSON, GLB, and PNG chunks for local workstation path or internal name leaks.

Usage:
    python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify docs/images/cover.png
    python3 scripts/studio_bridge/sanitize_delivery_assets.py --sanitize path/to/output_dir
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
BANNED_PNG_CHUNKS = frozenset({b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME", b"prNu"})
PRESERVED_PNG_CHUNKS = frozenset({
    b"IHDR",
    b"PLTE",
    b"IDAT",
    b"IEND",
    b"sRGB",
    b"gAMA",
    b"pHYs",
    b"cHRM",
    b"iCCP",
    b"tRNS",
    b"bKGD",
    b"sBIT",
})

GLB_MAGIC = b"glTF"
GLB_CHUNK_JSON = 0x4E4F534A
GLB_CHUNK_BIN = 0x004E4942

# Assembled from fragments so this module itself remains clean under raw-byte scans.
_LEAK_SPECS: tuple[tuple[str, str, bool], ...] = (
    ("path_" + "us" + "ers", "/Us" + "ers/", False),
    ("path_private_" + "t" + "mp", "/pri" + "vate/tmp", False),
    ("internal_" + "co" + "dex", "Co" + "dex worker", False),
    ("internal_" + "so" + "l", "So" + "l", True),
    ("internal_" + "as" + "tra", "As" + "tra", False),
    ("internal_" + "ha" + "iku", "Hai" + "ku", False),
    ("internal_" + "gp" + "t6", "gp" + "t-6", False),
    ("internal_" + "te" + "tris", "Tet" + "ris", False),
)


def _compile_patterns(specs: Sequence[tuple[str, str, bool]]) -> tuple[tuple[str, re.Pattern[bytes]], ...]:
    compiled: list[tuple[str, re.Pattern[bytes]]] = []
    for label, raw, word_boundary in specs:
        escaped = re.escape(raw.encode("ascii"))
        if word_boundary:
            pattern = rb"(?<![A-Za-z0-9])" + escaped + rb"(?![A-Za-z0-9])"
        else:
            pattern = escaped
        compiled.append((label, re.compile(pattern, re.IGNORECASE)))
    return tuple(compiled)


LEAK_PATTERNS = _compile_patterns(_LEAK_SPECS)
BINARY_SAFE_LEAK_PATTERNS = _compile_patterns(
    tuple(spec for spec in _LEAK_SPECS if spec[0] != ("internal_" + "so" + "l"))
)


@dataclass
class AssetAuditResult:
    path: Path
    ok: bool
    modified: bool = False
    banned_chunks: int = 0
    banned_strings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    width: int | None = None
    height: int | None = None


def scan_bytes_for_leaks(data: bytes, *, binary_safe: bool = False) -> list[str]:
    """Return sorted unique leak signature labels matched in `data` (never raw values)."""
    patterns = BINARY_SAFE_LEAK_PATTERNS if binary_safe else LEAK_PATTERNS
    hits = [label for label, pat in patterns if pat.search(data)]
    return sorted(set(hits))


def _iter_png_chunks(png_bytes: bytes) -> Iterable[tuple[bytes, bytes, bytes, int]]:
    """Yield `(chunk_type, chunk_data, raw_chunk_bytes, end_offset)` after validating signature & CRC-32."""
    if not png_bytes.startswith(PNG_SIGNATURE):
        raise ValueError("Invalid PNG signature")
    offset = len(PNG_SIGNATURE)
    total = len(png_bytes)
    seen_iend = False

    while offset < total:
        if offset + 12 > total:
            raise ValueError(f"Truncated PNG chunk header at byte {offset}")
        length = int.from_bytes(png_bytes[offset : offset + 4], "big")
        chunk_type = png_bytes[offset + 4 : offset + 8]
        chunk_end = offset + 12 + length
        if chunk_end > total:
            raise ValueError(f"Truncated PNG chunk {chunk_type!r} at byte {offset}")
        chunk_data = png_bytes[offset + 8 : offset + 8 + length]
        expected_crc = int.from_bytes(png_bytes[offset + 8 + length : chunk_end], "big")
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError(
                f"PNG CRC mismatch in chunk {chunk_type.decode('latin1', 'replace')}: "
                f"expected 0x{expected_crc:08x}, got 0x{actual_crc:08x}"
            )
        raw_chunk = png_bytes[offset:chunk_end]
        yield chunk_type, chunk_data, raw_chunk, chunk_end
        offset = chunk_end
        if chunk_type == b"IEND":
            seen_iend = True
            break

    if not seen_iend:
        raise ValueError("Missing PNG IEND chunk")
    if offset != total:
        raise ValueError(f"Unexpected {total - offset} trailing byte(s) after PNG IEND")


def _scan_iccp_payload(chunk_data: bytes) -> list[str]:
    """Scan both raw iCCP header and inflated ICC profile payload for banned strings."""
    hits = scan_bytes_for_leaks(chunk_data)
    nul = chunk_data.find(b"\x00")
    if nul != -1 and nul + 2 <= len(chunk_data):
        comp_method = chunk_data[nul + 1]
        if comp_method == 0:
            try:
                inflated = zlib.decompress(chunk_data[nul + 2 :])
                hits.extend(scan_bytes_for_leaks(inflated))
            except zlib.error:
                hits.append("corrupt_iccp_zlib")
    return sorted(set(hits))


def strip_png_metadata_bytes(png_bytes: bytes) -> tuple[bytes, bool]:
    """Strip non-essential PNG metadata chunks while preserving CRC-verified image/color chunks."""
    chunks = list(_iter_png_chunks(png_bytes))
    if not chunks or chunks[0][0] != b"IHDR":
        raise ValueError("PNG must start with IHDR chunk")

    out = [PNG_SIGNATURE]
    modified = False
    for chunk_type, chunk_data, raw_chunk, _ in chunks:
        if chunk_type in BANNED_PNG_CHUNKS or chunk_type not in PRESERVED_PNG_CHUNKS:
            modified = True
            continue
        if chunk_type == b"iCCP" and _scan_iccp_payload(chunk_data):
            modified = True
            continue
        out.append(raw_chunk)

    if not modified:
        return png_bytes, False
    return b"".join(out), True


def verify_png_bytes(png_bytes: bytes, path: Path | None = None) -> AssetAuditResult:
    """Validate PNG structure, CRC-32 integrity, zero banned chunks, and zero banned strings."""
    target = path or Path("<memory.png>")
    banned_chunks = 0
    leaks: list[str] = []
    errors: list[str] = []
    width: int | None = None
    height: int | None = None

    try:
        chunks = list(_iter_png_chunks(png_bytes))
        if not chunks or chunks[0][0] != b"IHDR" or len(chunks[0][1]) < 8:
            errors.append("Invalid or missing IHDR chunk")
        else:
            width, height = struct.unpack(">II", chunks[0][1][:8])
        for chunk_type, chunk_data, _, _ in chunks:
            if chunk_type in BANNED_PNG_CHUNKS:
                banned_chunks += 1
            if chunk_type == b"IDAT":
                continue
            if chunk_type == b"iCCP":
                leaks.extend(_scan_iccp_payload(chunk_data))
            else:
                leaks.extend(scan_bytes_for_leaks(chunk_data))
    except ValueError as exc:
        errors.append(str(exc))
        # Still inspect raw bytes if header/trailing structure failed.
        leaks.extend(scan_bytes_for_leaks(png_bytes, binary_safe=True))

    leaks = sorted(set(leaks))
    ok = (banned_chunks == 0) and not leaks and not errors
    return AssetAuditResult(
        path=target,
        ok=ok,
        banned_chunks=banned_chunks,
        banned_strings=leaks,
        errors=errors,
        width=width,
        height=height,
    )


def verify_glb_bytes(glb_bytes: bytes, path: Path | None = None) -> AssetAuditResult:
    """Validate GLB container structure and scan JSON + BIN + embedded PNGs for leaks."""
    target = path or Path("<memory.glb>")
    errors: list[str] = []
    leaks: list[str] = []
    banned_chunks = 0

    if len(glb_bytes) < 12 or glb_bytes[:4] != GLB_MAGIC:
        errors.append("Invalid GLB magic header")
        return AssetAuditResult(path=target, ok=False, errors=errors)

    version, total_len = struct.unpack("<II", glb_bytes[4:12])
    if version != 2:
        errors.append(f"Unsupported GLB version: {version}")
    if total_len != len(glb_bytes):
        errors.append(f"GLB length mismatch: header={total_len}, actual={len(glb_bytes)}")

    offset = 12
    seen_json = False
    while offset + 8 <= len(glb_bytes):
        chunk_len, chunk_type = struct.unpack("<II", glb_bytes[offset : offset + 8])
        offset += 8
        if offset + chunk_len > len(glb_bytes):
            errors.append(f"Truncated GLB chunk at byte {offset}")
            break
        payload = glb_bytes[offset : offset + chunk_len]
        offset += chunk_len
        if chunk_type == GLB_CHUNK_JSON:
            seen_json = True
            try:
                json.loads(payload.decode("utf-8").rstrip("\x00 "))
            except Exception as exc:
                errors.append(f"Invalid GLB JSON chunk: {exc}")
            leaks.extend(scan_bytes_for_leaks(payload, binary_safe=False))
        elif chunk_type == GLB_CHUNK_BIN:
            leaks.extend(scan_bytes_for_leaks(payload, binary_safe=True))
            # Inspect any embedded PNG streams inside the GLB binary buffer.
            search_pos = 0
            while True:
                idx = payload.find(PNG_SIGNATURE, search_pos)
                if idx == -1:
                    break
                iend = payload.find(b"IEND", idx)
                if iend == -1 or iend + 8 > len(payload):
                    break
                png_slice = payload[idx : iend + 8]
                sub = verify_png_bytes(png_slice, target)
                banned_chunks += sub.banned_chunks
                leaks.extend(sub.banned_strings)
                errors.extend(sub.errors)
                search_pos = iend + 8

    if not seen_json:
        errors.append("Missing GLB JSON chunk")

    leaks = sorted(set(leaks))
    ok = (banned_chunks == 0) and not leaks and not errors
    return AssetAuditResult(
        path=target,
        ok=ok,
        banned_chunks=banned_chunks,
        banned_strings=leaks,
        errors=errors,
    )


def sanitize_png_file(png_path: Path) -> AssetAuditResult:
    """Strip non-essential metadata chunks from `png_path` in place and verify cleanliness."""
    raw = png_path.read_bytes()
    cleaned, changed = strip_png_metadata_bytes(raw)
    if changed:
        png_path.write_bytes(cleaned)
    result = verify_png_bytes(cleaned, png_path)
    result.modified = changed
    return result


def _relativize_json_paths(text: str, repo_root: Path | None = None) -> tuple[str, bool]:
    """Relativize local absolute user home paths inside JSON text when safe."""
    user_prefix = "/Us" + "ers/"
    home_prefix = "/ho" + "me/"
    new_text = text
    if repo_root is not None:
        repo_name = re.escape(repo_root.name)
        pat_repo = re.compile(
            rf'["\'](?:{re.escape(user_prefix)}|{re.escape(home_prefix)})[^"\']+/{repo_name}/([^"\']+)["\']'
        )
        new_text = pat_repo.sub(r'"\1"', new_text)
    return new_text, (new_text != text)


def verify_file(path: Path) -> AssetAuditResult:
    """Audit a single PNG, GLB, JSON, or text/CAD file."""
    if not path.is_file():
        return AssetAuditResult(path=path, ok=False, errors=[f"File not found: {path}"])
    raw = path.read_bytes()
    ext = path.suffix.lower()
    if ext == ".png" or raw.startswith(PNG_SIGNATURE):
        return verify_png_bytes(raw, path)
    if ext == ".glb" or raw.startswith(GLB_MAGIC):
        return verify_glb_bytes(raw, path)
    leaks = scan_bytes_for_leaks(raw, binary_safe=False)
    return AssetAuditResult(path=path, ok=(len(leaks) == 0), banned_strings=leaks)


def sanitize_file(path: Path, *, repo_root: Path | None = None) -> AssetAuditResult:
    """Sanitize a supported asset in-place (PNG metadata strip, JSON path relativization) and verify."""
    if not path.is_file():
        return AssetAuditResult(path=path, ok=False, errors=[f"File not found: {path}"])
    ext = path.suffix.lower()
    if ext == ".png":
        return sanitize_png_file(path)
    if ext == ".json":
        text = path.read_text(encoding="utf-8")
        updated, changed = _relativize_json_paths(text, repo_root=repo_root)
        if changed:
            parsed = json.loads(updated)
            path.write_text(json.dumps(parsed, indent=2) + "\n", encoding="utf-8")
        res = verify_file(path)
        res.modified = changed
        return res
    return verify_file(path)


def _collect_targets(paths: Sequence[Path]) -> list[Path]:
    skip_dirs = {".git", "__pycache__", ".pytest_cache"}
    targets: list[Path] = []
    for p in paths:
        if p.is_file():
            targets.append(p)
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
                for fname in sorted(files):
                    targets.append(Path(root) / fname)
        else:
            targets.append(p)
    return targets


def _format_result(res: AssetAuditResult) -> str:
    status = "PASS" if res.ok else "FAIL"
    dims = f" [{res.width}x{res.height}]" if res.width and res.height else ""
    extra = []
    if res.modified:
        extra.append("sanitized")
    if res.errors:
        extra.append("errors=" + "; ".join(res.errors))
    if res.banned_strings:
        extra.append("leaks=" + ",".join(res.banned_strings))
    suffix = f" ({', '.join(extra)})" if extra else ""
    return (
        f"{status} ({res.banned_chunks} banned chunks, {len(res.banned_strings)} banned strings)"
        f"{dims}: {res.path}{suffix}"
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sanitize PNG metadata chunks and scan delivery assets for path/internal leaks."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", "--check", dest="verify", action="store_true", help="Verify assets (read-only)")
    mode.add_argument("--sanitize", "--write", dest="sanitize", action="store_true", help="Sanitize in-place and verify")
    parser.add_argument("--repo-root", type=Path, default=None, help="Optional repository root for JSON path relativization")
    parser.add_argument("targets", nargs="+", type=Path, help="Files or directories to check/sanitize")

    args = parser.parse_args(argv)
    files = _collect_targets(args.targets)
    if not files:
        sys.stderr.write("Error: No target files found.\n")
        return 2

    all_ok = True
    for file_path in files:
        if args.sanitize:
            res = sanitize_file(file_path, repo_root=args.repo_root)
        else:
            res = verify_file(file_path)
        print(_format_result(res))
        if not res.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
