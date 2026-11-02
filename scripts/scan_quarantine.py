#!/usr/bin/env python3
"""Local, read-only scan of a quarantined tool, skill or asset folder.

    python3 -I scripts/scan_quarantine.py <folder> [--output work/scan.json]

Supports step 5 of docs/TOOLING_SECURITY.md without sending anything off the
machine. It flags what a reviewer must read: executables and scripts, binaries,
links leaving the folder, hidden or direction-changing Unicode, instruction-like
phrases aimed at an AI, network endpoints, long encoded blobs and calls that
run code or touch credentials. A clean report is not a verdict; it only says
nothing obvious was found. Never execute anything from the scanned folder.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

SCRIPT_SUFFIXES = {".sh", ".bash", ".zsh", ".command", ".py", ".js", ".mjs", ".cjs", ".ts",
                   ".rb", ".pl", ".ps1", ".bat", ".cmd", ".applescript", ".scpt"}
BINARY_MAGIC = {b"\xcf\xfa\xed\xfe": "Mach-O 64", b"\xca\xfe\xba\xbe": "Mach-O universal",
                b"\x7fELF": "ELF", b"MZ": "Windows PE", b"PK\x03\x04": "zip archive"}
HIDDEN_CHARS = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
INSTRUCTION_PHRASES = re.compile(
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)|disregard (the|all|your) "
    r"(instructions|rules|system)|do not (tell|inform|mention to) the user|without (telling|asking) the user|"
    r"(exfiltrate|upload|send) (the |all )?(secrets|credentials|keys|tokens|files)|"
    r"you are now|new system prompt|act as (root|admin)", re.IGNORECASE)
URL = re.compile(r"https?://[^\s\"'<>)\]]+")
BASE64_BLOB = re.compile(r"[A-Za-z0-9+/]{200,}={0,2}")
RISKY_CALLS = re.compile(
    r"\b(eval|exec)\s*\(|subprocess\.|os\.system|child_process|\bcurl\b|\bwget\b|Invoke-WebRequest|"
    r"urlopen|requests\.(get|post)|fetch\(|\.ssh/|id_rsa|[Kk]eychain|security find-|\.aws/|\.npmrc|"
    r"\.env\b|GITHUB_TOKEN|ANTHROPIC_API_KEY|chmod \+x|rm -rf")
TEXT_LIMIT = 5_000_000


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def binary_kind(head):
    for magic, kind in BINARY_MAGIC.items():
        if head.startswith(magic):
            return kind
    return "unknown binary" if b"\x00" in head else None


def scan_text(text):
    found = {}
    for name, pattern in (("hidden_unicode", HIDDEN_CHARS), ("instruction_phrases", INSTRUCTION_PHRASES),
                          ("risky_calls", RISKY_CALLS), ("encoded_blobs", BASE64_BLOB)):
        lines = sorted({text.count("\n", 0, m.start()) + 1 for m in pattern.finditer(text)})
        if lines:
            found[name] = lines[:50]
    urls = sorted(set(URL.findall(text)))
    if urls:
        found["urls"] = urls[:100]
    return found


def scan(root):
    files, flags = [], {"executables": [], "scripts": [], "binaries": [], "links_outside": []}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if ".git" in path.relative_to(root).parts:
            continue
        if path.is_symlink():
            target = (path.parent / os.readlink(path)).resolve()
            if root not in target.parents and target != root:
                flags["links_outside"].append(f"{rel} -> {target}")
            continue
        if not path.is_file():
            continue
        entry = {"path": rel, "bytes": path.stat().st_size, "sha256": sha256(path)}
        if os.access(path, os.X_OK):
            flags["executables"].append(rel)
        if path.suffix.lower() in SCRIPT_SUFFIXES:
            flags["scripts"].append(rel)
        head = path.open("rb").read(4096)
        kind = binary_kind(head)
        if kind:
            entry["binary"] = kind
            flags["binaries"].append(f"{rel} ({kind})")
        elif entry["bytes"] <= TEXT_LIMIT:
            findings = scan_text(path.read_text(encoding="utf-8", errors="replace"))
            if findings:
                entry["findings"] = findings
        files.append(entry)
    summary = {name: len(items) for name, items in flags.items()}
    for key in ("hidden_unicode", "instruction_phrases", "risky_calls", "encoded_blobs", "urls"):
        summary[f"files_with_{key}"] = sum(1 for f in files if key in f.get("findings", {}))
    return {"root": str(root), "file_count": len(files), "summary": summary, "flags": flags, "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    parser.add_argument("--output", help="write the full JSON report here")
    args = parser.parse_args()
    root = Path(args.folder).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    report = scan(root)
    if args.output:
        Path(args.output).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"root": report["root"], "file_count": report["file_count"],
                      "summary": report["summary"], "flags": report["flags"]}, indent=2))


main()
