#!/usr/bin/env python3
"""Run deterministic structural checks against a Codex skill directory."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|FIXME|TBD)\b|\[TODO(?::[^\]]*)?\]", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    path: str


def finding(severity: str, code: str, message: str, path: Path) -> Finding:
    return Finding(severity, code, message, str(path))


def parse_simple_frontmatter(source: str) -> dict[str, str]:
    """Parse the two scalar fields allowed by this skill's package contract."""
    data: dict[str, str] = {}
    for line in source.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z0-9_-]+):\s*(.*)", line)
        if not match:
            raise ValueError(f"unsupported YAML syntax: {line}")
        key, value = match.groups()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'\"', "'"}:
            value = value[1:-1]
        data[key] = value
    return data


def parse_frontmatter(skill_md: Path) -> tuple[dict | None, str, list[Finding]]:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---(?:\s*\n|$)", text, re.DOTALL)
    if not match:
        return None, text, [finding("high", "invalid-frontmatter", "SKILL.md must start with YAML frontmatter.", skill_md)]
    try:
        data = parse_simple_frontmatter(match.group(1))
    except ValueError as exc:
        return None, text, [finding("high", "invalid-yaml", f"Cannot parse frontmatter: {exc}", skill_md)]
    return data, text, []


def check_links(root: Path, skill_md: Path, text: str) -> list[Finding]:
    results: list[Finding] = []
    for raw_target in LINK_RE.findall(text):
        target = raw_target.split("#", 1)[0].strip()
        if not target or "://" in target or target.startswith(("mailto:", "#")):
            continue
        resolved = (skill_md.parent / target).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            results.append(finding("high", "path-escape", f"Local link escapes the skill directory: {raw_target}", skill_md))
            continue
        if not resolved.exists():
            results.append(finding("high", "missing-resource", f"Referenced local path does not exist: {raw_target}", skill_md))
    return results


def review(root: Path) -> list[Finding]:
    results: list[Finding] = []
    if not root.is_dir():
        return [finding("high", "missing-directory", "Target skill directory does not exist.", root)]
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        return [finding("high", "missing-skill-md", "SKILL.md was not found.", skill_md)]

    metadata, text, parse_findings = parse_frontmatter(skill_md)
    results.extend(parse_findings)
    if metadata is not None:
        unexpected = sorted(set(metadata) - {"name", "description"})
        if unexpected:
            results.append(finding("medium", "unexpected-frontmatter", f"Unexpected frontmatter keys: {', '.join(unexpected)}", skill_md))
        name = metadata.get("name")
        description = metadata.get("description")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            results.append(finding("high", "invalid-name", "Name must use lowercase hyphen-case.", skill_md))
        elif name != root.name:
            results.append(finding("high", "name-mismatch", f"Frontmatter name '{name}' does not match directory '{root.name}'.", skill_md))
        if not isinstance(description, str) or not description.strip():
            results.append(finding("high", "missing-description", "Description must explain the skill and its trigger context.", skill_md))
        elif len(description) > 1024:
            results.append(finding("medium", "long-description", "Description exceeds 1024 characters.", skill_md))

    if PLACEHOLDER_RE.search(text):
        results.append(finding("medium", "placeholder", "SKILL.md contains an unfinished placeholder.", skill_md))
    if len(text.splitlines()) > 500:
        results.append(finding("medium", "large-skill-md", "SKILL.md exceeds 500 lines; assess step decomposition and progressive disclosure.", skill_md))
    results.extend(check_links(root, skill_md, text))

    agent_file = root / "agents" / "openai.yaml"
    if agent_file.is_file() and metadata and isinstance(metadata.get("name"), str):
        agent_text = agent_file.read_text(encoding="utf-8")
        expected = f"${metadata['name']}"
        if expected not in agent_text:
            results.append(finding("medium", "default-prompt-name", f"agents/openai.yaml should mention '{expected}' in default_prompt.", agent_file))

    for cache in root.rglob("__pycache__"):
        results.append(finding("low", "generated-cache", "Remove generated Python cache from the skill package.", cache))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_directory", type=Path)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    args = parser.parse_args()
    findings = review(args.skill_directory.resolve())
    if args.json:
        print(json.dumps({"findings": [asdict(item) for item in findings]}, indent=2))
    elif findings:
        for item in findings:
            print(f"[{item.severity.upper()}] {item.code}: {item.message} ({item.path})")
    else:
        print("Structural checks passed. Continue with semantic review.")
    return 1 if any(item.severity in {"critical", "high"} for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
