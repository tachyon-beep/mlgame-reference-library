#!/usr/bin/env python3
"""Wall check for the MLGame Reference Library.

1. Manifests: every folder directly under engines/, settings/, games/ and
   impaired/ must hold a valid library.yaml (schema: tools/library_schema.md).
   docs/library.yaml and archive/library.yaml are checked when present.
2. Wall: no file outside impaired/ may contain a term from tools/wall_terms.txt,
   in its path or its text, unless its path matches a glob in
   tools/wall_allow.txt. Binary files are skipped.

Standard library only. Exits 0 when clean, 1 on any failure, 2 on a usage or
setup error.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path

GRID_DIRS = {
    "engines": "engine",
    "settings": "setting",
    "games": "game",
    "impaired": "impaired",
}
OPTIONAL_MANIFESTS = {"docs": "docs", "archive": "archive"}
KINDS = {"engine", "setting", "game", "impaired", "docs", "archive"}
STATUSES = {"active", "paused", "frozen"}
REQUIRED = ("kind", "name", "title", "licence", "ml_clean", "status")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
WALLED = "impaired"
BINARY_SNIFF = 8192


class ManifestError(ValueError):
    pass


def parse_manifest(text: str) -> dict:
    """Parse the restricted `key: value` subset of YAML described in the schema."""
    data: dict = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        if line != stripped:
            raise ManifestError(f"line {lineno}: nested or indented values are not supported")
        if stripped == "---":
            continue
        key, sep, value = stripped.partition(":")
        key = key.strip()
        if not sep or not key or not re.match(r"^[A-Za-z_][A-Za-z0-9_-]*$", key):
            raise ManifestError(f"line {lineno}: expected 'key: value'")
        if key in data:
            raise ManifestError(f"line {lineno}: duplicate key '{key}'")
        data[key] = _parse_value(value.strip(), lineno)
    return data


def _parse_value(value: str, lineno: int):
    if value[:1] in ("'", '"'):
        quote = value[0]
        end = value.find(quote, 1)
        if end == -1:
            raise ManifestError(f"line {lineno}: unterminated quoted value")
        rest = value[end + 1 :].strip()
        if rest and not rest.startswith("#"):
            raise ManifestError(f"line {lineno}: text after quoted value")
        return value[1:end]
    value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
    if value in ("", "null", "~", "Null", "NULL"):
        return None
    if value in ("true", "True", "TRUE"):
        return True
    if value in ("false", "False", "FALSE"):
        return False
    if value[:1] in ("[", "{", "|", ">", "&", "*", "!"):
        raise ManifestError(f"line {lineno}: only plain scalar values are supported")
    return value


def check_manifests(root: Path) -> list[str]:
    errors: list[str] = []
    manifests: dict[tuple[str, str], dict] = {}

    for top, kind in GRID_DIRS.items():
        base = root / top
        if not base.is_dir():
            errors.append(f"{top}/: folder is missing")
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            rel = f"{top}/{folder.name}"
            path = folder / "library.yaml"
            if not path.is_file():
                errors.append(f"{rel}/library.yaml: missing")
                continue
            data = _load(path, rel, errors)
            if data is None:
                continue
            _check_common(data, rel, kind, folder.name, errors)
            manifests[(top, folder.name)] = data

    for top, kind in OPTIONAL_MANIFESTS.items():
        path = root / top / "library.yaml"
        if path.is_file():
            data = _load(path, top, errors)
            if data is not None:
                _check_common(data, top, kind, top, errors)

    # Cross-references: games (and impaired folders that declare them).
    for (top, name), data in manifests.items():
        if top not in ("games", "impaired"):
            continue
        rel = f"{top}/{name}/library.yaml"
        for ref_key, ref_top in (("engine", "engines"), ("setting", "settings")):
            present = ref_key in data
            value = data.get(ref_key)
            if value is None:
                if top == "games" and data.get("status") != "paused":
                    how = "is null" if present else "is missing"
                    errors.append(
                        f"{rel}: '{ref_key}' {how}; a game may leave it null or out "
                        f"only when status is paused"
                    )
                continue
            if not isinstance(value, str) or not SLUG.match(value):
                errors.append(f"{rel}: '{ref_key}' must be a slug or null, got {value!r}")
                continue
            target = manifests.get((ref_top, value))
            if target is None:
                errors.append(f"{rel}: '{ref_key}: {value}' names no folder {ref_top}/{value}/ with a manifest")
                continue
            if data.get("ml_clean") is True and target.get("ml_clean") is False:
                errors.append(
                    f"{rel}: ml_clean is true but its {ref_key} {ref_top}/{value} has ml_clean: false"
                )
    return errors


def _load(path: Path, rel: str, errors: list[str]):
    try:
        return parse_manifest(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        errors.append(f"{rel}/library.yaml: not UTF-8 text")
    except ManifestError as exc:
        errors.append(f"{rel}/library.yaml: {exc}")
    return None


def _check_common(data: dict, rel: str, kind: str, folder_name: str, errors: list[str]) -> None:
    where = f"{rel}/library.yaml"
    for key in REQUIRED:
        if key not in data or data[key] is None or data[key] == "":
            errors.append(f"{where}: required key '{key}' is missing or empty")
    k = data.get("kind")
    if k is not None and k not in KINDS:
        errors.append(f"{where}: kind '{k}' is not one of {sorted(KINDS)}")
    elif k is not None and k != kind:
        errors.append(f"{where}: kind is '{k}' but folders here must be '{kind}'")
    name = data.get("name")
    if name is not None:
        if not isinstance(name, str) or not SLUG.match(name):
            errors.append(f"{where}: name {name!r} is not a lowercase slug")
        elif name != folder_name:
            errors.append(f"{where}: name '{name}' does not match folder name '{folder_name}'")
    for key in ("title", "licence"):
        if key in data and data[key] is not None and not isinstance(data[key], str):
            errors.append(f"{where}: '{key}' must be text")
    if "ml_clean" in data and data["ml_clean"] is not None and not isinstance(data["ml_clean"], bool):
        errors.append(f"{where}: ml_clean must be true or false")
    if kind == "impaired" and data.get("ml_clean") is not False:
        errors.append(f"{where}: ml_clean must be false under impaired/")
    status = data.get("status")
    if status is not None and status not in STATUSES:
        errors.append(f"{where}: status '{status}' is not one of {sorted(STATUSES)}")
    # A game's engine/setting keys are checked with the cross-references.


def load_list(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(path)
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            items.append(line)
    return items


def compile_terms(terms: list[str]) -> list[tuple[str, re.Pattern]]:
    compiled = []
    for term in terms:
        parts = []
        for ch in term:
            if ch in "'’":
                parts.append("['’]")
            elif ch.isspace():
                if not parts or parts[-1] != r"\s+":
                    parts.append(r"\s+")
            else:
                parts.append(re.escape(ch))
        pattern = r"(?<![A-Za-z0-9])" + "".join(parts) + r"(?![A-Za-z0-9])"
        compiled.append((term, re.compile(pattern, re.IGNORECASE)))
    return compiled


def list_files(root: Path) -> list[str]:
    """Tracked files plus untracked files that are not ignored."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            check=True,
            capture_output=True,
        ).stdout
        files = sorted({f for f in out.decode("utf-8", "surrogateescape").split("\0") if f})
    except (OSError, subprocess.CalledProcessError):
        files = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for fn in filenames:
                files.append(os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/"))
        files.sort()
    return files


def is_binary(chunk: bytes) -> bool:
    return b"\0" in chunk


def check_wall(root: Path, terms, allow: list[str]) -> list[str]:
    errors: list[str] = []
    for rel in list_files(root):
        if rel == WALLED or rel.startswith(WALLED + "/"):
            continue
        if any(fnmatch.fnmatchcase(rel, g) for g in allow):
            continue
        for term, rx in terms:
            if rx.search(rel):
                errors.append(f"{rel}: path contains '{term}'")
        path = root / rel
        if not path.is_file() or path.is_symlink():
            continue
        try:
            with open(path, "rb") as fh:
                head = fh.read(BINARY_SNIFF)
                if is_binary(head):
                    continue
                body = head + fh.read()
        except OSError as exc:
            errors.append(f"{rel}: cannot read ({exc})")
            continue
        text = body.decode("utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            for term, rx in terms:
                if rx.search(line):
                    errors.append(f"{rel}:{lineno}: contains '{term}'")
    return errors


def main(argv=None) -> int:
    default_root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=default_root, help="repository root (default: this repo)")
    ap.add_argument("--terms", type=Path, help="denylist file (default: tools/wall_terms.txt)")
    ap.add_argument("--allow", type=Path, help="allowlist file (default: tools/wall_allow.txt)")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    try:
        terms = compile_terms(load_list(args.terms or root / "tools/wall_terms.txt"))
        allow = load_list(args.allow or root / "tools/wall_allow.txt")
    except FileNotFoundError as exc:
        print(f"wall_check: config file not found: {exc}", file=sys.stderr)
        return 2
    if not terms:
        print("wall_check: the denylist is empty", file=sys.stderr)
        return 2

    manifest_errors = check_manifests(root)
    wall_errors = check_wall(root, terms, allow)

    for e in manifest_errors:
        print(f"MANIFEST {e}")
    for e in wall_errors:
        print(f"WALL {e}")
    if manifest_errors or wall_errors:
        print(
            f"wall_check: FAIL ({len(manifest_errors)} manifest problem(s), "
            f"{len(wall_errors)} wall breach(es))"
        )
        return 1
    print(f"wall_check: OK (manifests valid; {len(terms)} terms checked outside {WALLED}/)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
