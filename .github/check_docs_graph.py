"""Compare repo-map's public delegation table with its Mermaid graph.

Only the table with Package and Delegates to headers is used. The first
joseph-* token identifies each row; only exact table package names and the
literal phrase private backend produce edges. One Mermaid fence is required.
Only flowchart TD/LR, declarations, comments and directed edges are accepted.
Every package must be declared. private_backend must be labeled private backend
and is allowed only as a target when the literal phrase occurs in the table.
This is a text projection, not an import graph or a public-boundary scanner.
"""

import argparse
import re
import sys
from pathlib import Path

PACKAGE = re.compile(r"(?<![\w-])joseph-[\w-]+(?![\w-])")
ID = r"[\w-]+"


def check(text: str) -> list[str]:
    lines = text.splitlines()
    blocks: list[list[str]] = []
    active = None
    body: list[str] | None = None
    visible = []
    for line in lines:
        visible.append(line if active is None and not re.match(r"^\s*(`{3,}|~{3,})", line) else "")
        fence = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if active is None and fence:
            active = fence.group(1)
            body = [] if active == "```" and fence.group(2).strip() == "mermaid" else None
        elif (
            active
            and fence
            and fence.group(1)[0] == active[0]
            and len(fence.group(1)) >= len(active)
            and not fence.group(2).strip()
        ):
            if body is not None:
                blocks.append(body)
            active = None
            body = None
        elif body is not None:
            body.append(line)
    tables = []
    for i, line in enumerate(visible):
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if line.lstrip().startswith("|") and "Package" in cells and "Delegates to" in cells:
            tables.append((i, cells))
    if len(tables) != 1:
        return ["missing or ambiguous delegation table"]
    start, header = tables[0]
    rows = []
    delimiter = (
        [cell.strip() for cell in re.split(r"(?<!\\)\|", visible[start + 1].strip().strip("|"))]
        if start + 1 < len(visible)
        else []
    )
    if len(delimiter) != len(header) or not all(
        re.fullmatch(r":?-{3,}:?", cell) for cell in delimiter
    ):
        return [f"malformed delegation table at line {start + 2}"]
    for number, line in enumerate(visible[start + 2 :], start + 3):
        if not line.lstrip().startswith("|"):
            break
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if len(cells) != len(header):
            return [f"malformed delegation table at line {number}"]
        match = PACKAGE.search(cells[header.index("Package")])
        if not match:
            return ["malformed package row"]
        rows.append((match.group(), cells[header.index("Delegates to")]))
    names = {name for name, _ in rows}
    if not rows or len(names) != len(rows):
        return ["empty or duplicate package rows"]
    expected: set[tuple[str, str]] = set()
    for source, cell in rows:
        expected.update(
            (source, match.group()) for match in PACKAGE.finditer(cell) if match.group() in names
        )
        if "private backend" in cell:
            expected.add((source, "private_backend"))
    private = any(target == "private_backend" for _, target in expected)
    if len(blocks) != 1:
        return ["expected exactly one Mermaid fence"]
    body = [line.strip() for line in blocks[0] if line.strip()]
    if not body or body[0] not in {"flowchart TD", "flowchart LR"}:
        return ["invalid Mermaid flowchart header"]
    errors = []
    declared = set()
    edges = set()
    allowed = names | ({"private_backend"} if private else set())
    for line in body[1:]:
        if line.startswith("%%"):
            continue
        edge = re.fullmatch(rf"({ID})\s*-->\s*({ID})", line)
        node = re.fullmatch(rf'({ID})(?:\["([^"\n]*)"\])?', line)
        if edge:
            source, target = edge.groups()
            if source not in allowed or target not in allowed or source == "private_backend":
                errors.append(f"invalid edge: {line}")
            else:
                edges.add((source, target))
        elif node:
            name, label = node.groups()
            if (
                name not in allowed
                or name in declared
                or (name == "private_backend" and label != "private backend")
            ):
                errors.append(f"invalid declaration: {line}")
            declared.add(name)
        else:
            errors.append(f"malformed Mermaid line: {line}")
    for name in sorted(allowed - declared):
        errors.append(f"missing node: {name}")
    for source, target in sorted(expected - edges):
        errors.append(f"missing edge: {source} --> {target}")
    for source, target in sorted(edges - expected):
        errors.append(f"unexpected edge: {source} --> {target}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="check-docs-graph")
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if not args.root.is_dir():
            raise OSError("root is not a directory")
        errors = check((args.root / "contracts/repo-map.md").read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        print(f"check-docs-graph: {exc}", file=sys.stderr)
        return 2
    for error in errors:
        print(f"FAIL contracts/repo-map.md: {error}")
    print(f"check-docs-graph: FAIL={len(errors)}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
