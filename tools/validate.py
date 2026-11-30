#!/usr/bin/env python3
"""Check evidence sets before they are published (see POLICY.md and docs/manifest.md).

    python3 tools/validate.py                         # every set under projects/
    python3 tools/validate.py projects/<p>/sets/<id>  # some sets

Python 3 standard library only. Exit code 0 when every set passes, 1 otherwise; each problem is
printed as ``<set>: <problem>``.

Checks:
- the layout: projects/<project>/sets/<set-id>/manifest.json, the folder names matching the manifest;
- the manifest against schema/manifest-v1.schema.json (the subset of JSON Schema it uses);
- every file listed exists with its SHA-256 and size, and no file is left unlisted;
- every case's files are listed; the set's result agrees with its cases;
- the limits: 5 MB a file, 25 MB a set, text files in UTF-8;
- content that is never published: e-mail addresses, known secret formats, private key blocks,
  personal home folders, links to hosts other than GitHub's, em dashes in text.
It cannot know every secret or private name: a person reviews each set too (POLICY.md).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "manifest-v1.schema.json"
FILE_LIMIT = 5_000_000
SET_LIMIT = 25_000_000
TEXT_TYPES = ("text/", "application/json", "application/xml", "image/svg+xml")

FORBIDDEN = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"), "an e-mail address"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b"), "a GitHub token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "an AWS access key"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "a Slack token"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"]?[^\s'\"]{8,}"), "a credential"),
    (re.compile(r"/home/(?!runner\b)[A-Za-z0-9_.-]+|/Users/(?!runner\b)[A-Za-z0-9_.-]+|C:\\Users\\(?!runneradmin\b)"),
     "a personal home folder"),
    (re.compile("\u2014"), "an em dash"),
]
URL = re.compile(r"https?://([A-Za-z0-9.-]+)[^\s\"'<>)]*")
ALLOWED_HOSTS = re.compile(r"^(github\.com|([a-z0-9-]+\.)*githubusercontent\.com|json-schema\.org)$")
LOOPBACK = re.compile(r"^(127\.0\.0\.1|localhost)$")  # the CI runner's own local servers: no host of anyone's
# What a terminal screenshot as SVG (Textual's export) carries by itself, and nothing else, each exactly:
# the SVG namespace, the four files of the public FiraCode 6.2.0 web font it names, and Textual's credit
# link. Another version, another file or another path of those hosts is refused like any other link.
FIRACODE = "https://cdnjs.cloudflare.com/ajax/libs/firacode/6.2.0/"
SVG_REFERENCES = frozenset({
    "http://www.w3.org/2000/svg",
    FIRACODE + "woff2/FiraCode-Regular.woff2",
    FIRACODE + "woff/FiraCode-Regular.woff",
    FIRACODE + "woff2/FiraCode-Bold.woff2",
    FIRACODE + "woff/FiraCode-Bold.woff",
    "https://www.textualize.io",
})


# ------------------------------------------------------------------ JSON Schema (the subset used)
def check_schema(value, schema: dict, defs: dict, where: str = "manifest") -> list[str]:
    if "$ref" in schema:
        return check_schema(value, defs[schema["$ref"].split("/")[-1]], defs, where)
    problems: list[str] = []
    if "oneOf" in schema:
        fits = [s for s in schema["oneOf"] if not check_schema(value, s, defs, where)]
        return [] if len(fits) == 1 else [f"{where}: matches {len(fits)} of the allowed forms, not exactly one"]
    if "anyOf" in schema:
        return [] if any(not check_schema(value, s, defs, where) for s in schema["anyOf"]) \
            else [f"{where}: matches none of the allowed forms"]
    if "const" in schema and value != schema["const"]:
        return [f"{where}: must be {schema['const']!r}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{where}: must be one of {schema['enum']}"]
    kind = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "null": type(None)}
    if kind and (not isinstance(value, types[kind]) or (kind in ("integer", "number") and isinstance(value, bool))):
        return [f"{where}: must be {kind}"]
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            problems.append(f"{where}: too short")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            problems.append(f"{where}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            problems.append(f"{where}: below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            problems.append(f"{where}: above {schema['maximum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            problems.append(f"{where}: needs at least {schema['minItems']} item(s)")
        for i, item in enumerate(value):
            problems += check_schema(item, schema.get("items", {}), defs, f"{where}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                problems.append(f"{where}: {key} is missing")
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key in props:
                problems += check_schema(item, props[key], defs, f"{where}.{key}")
            elif extra is False:
                problems.append(f"{where}: unknown field {key}")
            elif isinstance(extra, dict):
                problems += check_schema(item, extra, defs, f"{where}.{key}")
    return problems


# ------------------------------------------------------------------ one set
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def content_problems(name: str, text: str, media_type: str = "text/plain") -> list[str]:
    problems = [f"{name}: {what}" for pattern, what in FORBIDDEN if pattern.search(text)]
    for match in URL.finditer(text):
        host, url = match.group(1).lower(), match.group(0)
        if ALLOWED_HOSTS.match(host) or LOOPBACK.match(host):
            continue
        if media_type == "image/svg+xml" and url in SVG_REFERENCES:
            continue
        problems.append(f"{name}: a link to {host} (only GitHub's hosts)")
    return problems


def check_set(folder: Path, schema: dict) -> list[str]:
    manifest_path = folder / "manifest.json"
    if not manifest_path.is_file():
        return ["no manifest.json"]
    raw = manifest_path.read_bytes()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        return [f"manifest.json is not UTF-8 JSON: {e}"]
    problems = check_schema(manifest, schema, schema.get("$defs", {}))
    problems += content_problems("manifest.json", raw.decode("utf-8"))
    if problems:
        return problems

    if manifest["set"] != folder.name:
        problems.append(f"set {manifest['set']!r} is not the folder's name {folder.name!r}")
    if folder.parent.name != "sets" or folder.parent.parent.name != manifest["project"]:
        problems.append(f"the set is not under projects/{manifest['project']}/sets/")
    if not manifest["set"].endswith("-" + manifest["suite"]) and not re.search(
            rf"-{re.escape(manifest['suite'])}-[0-9]+$", manifest["set"]):
        problems.append("set does not end with its suite")
    if manifest["set"][11:18] != manifest["subject"]["commit"][:7]:
        problems.append("set's commit7 is not the subject's commit")
    if manifest["started_at"] > manifest["finished_at"]:
        problems.append("started_at is after finished_at")

    listed = {}
    for entry in manifest["files"]:
        if entry["path"] in listed:
            problems.append(f"{entry['path']}: listed twice")
        listed[entry["path"]] = entry
    on_disk = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() or p.is_symlink()}
    on_disk.discard("manifest.json")
    for path in sorted(on_disk - set(listed)):
        problems.append(f"{path}: on disk but not in the manifest")
    total = len(raw)
    for path, entry in listed.items():
        file = folder / path
        if file.is_symlink():
            problems.append(f"{path}: a symbolic link")
            continue
        if not file.is_file():
            problems.append(f"{path}: listed but missing")
            continue
        size = file.stat().st_size
        total += size
        if size != entry["bytes"]:
            problems.append(f"{path}: {size} bytes, the manifest says {entry['bytes']}")
        if size > FILE_LIMIT:
            problems.append(f"{path}: larger than {FILE_LIMIT} bytes")
        if sha256(file) != entry["sha256"]:
            problems.append(f"{path}: its SHA-256 is not the manifest's")
        if entry["media_type"].startswith(TEXT_TYPES):
            try:
                problems += content_problems(path, file.read_text(encoding="utf-8"), entry["media_type"])
            except UnicodeDecodeError:
                problems.append(f"{path}: a text file that is not UTF-8")
    if total > SET_LIMIT:
        problems.append(f"the set is larger than {SET_LIMIT} bytes")

    results = []
    for case in manifest["cases"]:
        results.append(case["result"])
        for path in case["files"]:
            if path not in listed:
                problems.append(f"case {case['id']}: {path} is not in files")
    ids = [c["id"] for c in manifest["cases"]]
    if len(ids) != len(set(ids)):
        problems.append("a case is listed twice")
    expected = ("failed" if any(r in ("failed", "error") for r in results)
                else "partial" if any(r == "skipped" for r in results) else "passed")
    if manifest["result"] != expected:
        problems.append(f"result {manifest['result']!r}, but the cases say {expected!r}")
    return problems


def sets_under(paths: list[Path]) -> list[Path]:
    found = []
    for path in paths:
        if (path / "manifest.json").exists() or path.parent.name == "sets":
            found.append(path)
        else:
            found += sorted(p for p in path.glob("projects/*/sets/*") if p.is_dir()) if path == ROOT else \
                sorted(p for p in path.rglob("*") if p.is_dir() and p.parent.name == "sets")
    return found


def check_documents(root: Path = ROOT) -> list[str]:
    """The repository's own documents: UTF-8 and no em dashes (the sets are checked in full above)."""
    problems = []
    for path in sorted(root.glob("*.md")) + sorted(root.glob("docs/**/*.md")) + sorted(root.glob("projects/*/README.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{path.relative_to(root)}: not UTF-8")
            continue
        if "\u2014" in text:
            problems.append(f"{path.relative_to(root)}: an em dash")
    return problems


def main(argv: list[str]) -> int:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    targets = sets_under([Path(a).resolve() for a in argv] or [ROOT])
    failed = False
    if not argv:
        for problem in check_documents():
            print(problem)
            failed = True
    for folder in targets:
        problems = check_set(folder, schema)
        for problem in problems:
            print(f"{folder.name}: {problem}")
        failed = failed or bool(problems)
    print(f"{len(targets)} set(s) checked, {'problems found' if failed else 'all pass'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
