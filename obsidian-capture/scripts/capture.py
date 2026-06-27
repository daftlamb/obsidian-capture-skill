#!/usr/bin/env python3
"""Write Codex/AI summaries into an Obsidian vault."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_CONFIG = Path.home() / ".config" / "obsidian-capture" / "config.json"


def load_config(path: Path | None) -> dict[str, Any]:
    config_path = path or DEFAULT_CONFIG
    if not config_path.exists():
        return {}
    try:
        with config_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Config is not valid JSON: {config_path}\n{exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"Config must be a JSON object: {config_path}")
    return data


def split_tags(value: str | list[str] | None) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        raw = value
    else:
        raw = re.split(r"[,;\s]+", value)

    tags: list[str] = []
    seen: set[str] = set()
    for item in raw:
        tag = str(item).strip().lstrip("#")
        tag = re.sub(r"\s+", "-", tag)
        if not tag or tag in seen:
            continue
        seen.add(tag)
        tags.append(tag)
    return tags


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def safe_relative_path(value: str) -> Path:
    candidate = Path(value)
    if candidate.is_absolute():
        raise SystemExit(f"Folder must be relative to the vault: {value}")
    parts = [part for part in candidate.parts if part not in ("", ".")]
    if any(part == ".." for part in parts):
        raise SystemExit(f"Folder cannot contain '..': {value}")
    return Path(*parts) if parts else Path()


def slugify(title: str) -> str:
    text = title.strip().lower()
    text = re.sub(r"[^\w\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-_")
    return text[:80] or "obsidian-capture"


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    for index in range(2, 1000):
        candidate = path.with_name(f"{stem}-{index}{suffix}")
        if not candidate.exists():
            return candidate
    raise SystemExit(f"Could not find an available filename near: {path}")


def read_body(args: argparse.Namespace) -> str:
    body_parts: list[str] = []
    if args.body:
        body_parts.append(args.body)
    if args.body_file:
        body_parts.append(Path(args.body_file).read_text(encoding="utf-8"))
    if not body_parts and not sys.stdin.isatty():
        body_parts.append(sys.stdin.read())
    body = "\n\n".join(part.strip() for part in body_parts if part.strip())
    if not body:
        raise SystemExit("Provide note content with --body, --body-file, or stdin.")
    return body.rstrip() + "\n"


def resolve_vault(args: argparse.Namespace, config: dict[str, Any]) -> Path:
    value = args.vault or os.environ.get("OBSIDIAN_VAULT") or config.get("vault")
    if not value:
        raise SystemExit(
            "Missing vault path. Use --vault, set OBSIDIAN_VAULT, or configure "
            f"{DEFAULT_CONFIG}."
        )
    vault = Path(str(value)).expanduser().resolve()
    if not vault.exists() or not vault.is_dir():
        raise SystemExit(f"Vault does not exist or is not a directory: {vault}")
    return vault


def ensure_inside_vault(vault: Path, path: Path) -> None:
    try:
        path.resolve().relative_to(vault)
    except ValueError as exc:
        raise SystemExit(f"Refusing to write outside vault: {path}") from exc


def render_frontmatter(title: str, source: str, tags: list[str]) -> str:
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    lines = [
        "---",
        f"title: {yaml_string(title)}",
        f"created: {yaml_string(now)}",
        f"source: {yaml_string(source)}",
        "tags:",
    ]
    lines.extend(f"  - {yaml_string(tag)}" for tag in tags)
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def write_new_note(
    vault: Path,
    folder: str,
    title: str,
    source: str,
    tags: list[str],
    body: str,
    dry_run: bool,
) -> Path:
    destination_dir = vault / safe_relative_path(folder)
    ensure_inside_vault(vault, destination_dir)
    filename = f"{datetime.now().strftime('%Y-%m-%d')}-{slugify(title)}.md"
    destination = unique_path(destination_dir / filename)
    content = render_frontmatter(title, source, tags) + f"# {title}\n\n" + body
    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    return destination


def append_daily_entry(
    vault: Path,
    daily_folder: str,
    title: str,
    tags: list[str],
    body: str,
    dry_run: bool,
) -> Path:
    destination_dir = vault / safe_relative_path(daily_folder)
    ensure_inside_vault(vault, destination_dir)
    destination = destination_dir / f"{datetime.now().strftime('%Y-%m-%d')}.md"
    tag_line = " ".join(f"#{tag}" for tag in tags)
    entry = (
        f"\n\n## {datetime.now().strftime('%H:%M')} - {title}\n\n"
        f"tags: {tag_line}\n\n"
        f"{body}"
    )
    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("a", encoding="utf-8") as handle:
            handle.write(entry)
    return destination


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Save Markdown notes or daily entries into an Obsidian vault."
    )
    parser.add_argument("--config", help="Path to config JSON file.")
    parser.add_argument("--vault", help="Path to the Obsidian vault.")
    parser.add_argument("--folder", help="Folder for new notes, relative to vault.")
    parser.add_argument("--daily-folder", help="Daily note folder, relative to vault.")
    parser.add_argument("--mode", choices=("new", "daily"), default="new")
    parser.add_argument("--title", required=True, help="Note or entry title.")
    parser.add_argument("--tags", help="Comma, space, or semicolon separated tags.")
    parser.add_argument("--source", help="Source label for frontmatter.")
    parser.add_argument("--body", help="Markdown body.")
    parser.add_argument("--body-file", help="Path to a UTF-8 Markdown body file.")
    parser.add_argument("--dry-run", action="store_true", help="Print path without writing.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config(Path(args.config).expanduser() if args.config else None)
    vault = resolve_vault(args, config)
    body = read_body(args)

    folder = args.folder or config.get("folder") or "Inbox/AI Notes"
    daily_folder = args.daily_folder or config.get("daily_folder") or "Daily"
    source = args.source or config.get("source") or "codex"
    tags = split_tags(config.get("default_tags")) + split_tags(args.tags)
    tags = split_tags(tags)

    if args.mode == "daily":
        destination = append_daily_entry(vault, str(daily_folder), args.title, tags, body, args.dry_run)
    else:
        destination = write_new_note(vault, str(folder), args.title, source, tags, body, args.dry_run)

    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
