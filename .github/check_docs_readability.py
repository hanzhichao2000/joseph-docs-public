"""Check direct contract summaries, glossary definitions and length warnings.

The first level-two heading after H1 must be TL;DR, ending at the first
blank line, next heading or EOF. Its ten-line block must contain four nonempty labeled fields and
[Glossary](glossary.md). Glossary terms are exact level-two headings with
nonempty text; at least one term is required and TL;DR is ignored. First-use scanning starts after the summary,
ignores fences, URLs and link destinations, and matches case-sensitive terms
at identifier boundaries. The mandatory summary link precedes those uses.
Sections over 80 lines warn. Sentences outside fences, headings and tables
split on . ! ? 。 ！ ？ followed by whitespace or EOF; over 25 whitespace
words or 200 Unicode characters warns. Lines join with spaces, and blank
lines end paragraphs. This deliberately does not parse full Markdown or NLP.
"""

import argparse
import re
import sys
from collections.abc import Iterator
from pathlib import Path

HEADING = re.compile(r"^#{1,6}\s+")
SECTION = re.compile(r"^##\s+(.+?)\s*$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
LINK = "[Glossary](glossary.md)"


def unfenced(lines: list[str]) -> Iterator[str]:
    active = None
    for line in lines:
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if active is None:
                active = marker
            elif marker[0] == active[0] and len(marker) >= len(active):
                active = None
            yield ""
        else:
            yield "" if active else line


def glossary(lines: list[str]) -> list[tuple[str, bool]]:
    entries = []
    current = None
    definition: list[str] = []
    for line in [*unfenced(lines), "## TL;DR"]:
        match = SECTION.match(line)
        if match:
            if current is not None:
                entries.append((current, bool("".join(definition).strip())))
            current = match.group(1) if match.group(1) != "TL;DR" else None
            definition = []
        elif current is not None:
            definition.append(line)
    return entries


def inspect(lines: list[str], terms: list[str]) -> tuple[list[str], list[tuple[int, str]]]:
    failures = []
    warnings: list[tuple[int, str]] = []
    clean = list(unfenced(lines))
    h1 = next((i for i, line in enumerate(clean) if re.match(r"^#\s+", line)), -1)
    sections = [i for i, line in enumerate(clean) if SECTION.match(line)]
    first = next((i for i in sections if i > h1), None) if h1 >= 0 else None
    end = len(lines)
    summary = []
    if first is None or clean[first].strip() != "## TL;DR":
        failures.append("missing TL;DR")
    else:
        end = next(
            (
                i
                for i in range(first + 1, len(lines))
                if not lines[i].strip() or HEADING.match(clean[i])
            ),
            len(lines),
        )
        summary = lines[first:end]
        if len(summary) > 10:
            failures.append("TL;DR exceeds 10 lines")
        for label in ("Scope", "Not covered", "Dependencies", "Audience"):
            if not any(re.match(rf"^\s*(?:[-*]\s*)?{label}:\s*\S", line) for line in summary):
                failures.append(f"missing or empty {label}:")
        if LINK not in "\n".join(summary):
            failures.append("missing glossary link in TL;DR")
    for index, start in enumerate(sections):
        stop = sections[index + 1] if index + 1 < len(sections) else len(lines)
        if stop - start > 80:
            warnings.append((start + 1, f"section {stop - start} lines"))
    content = clean.copy()
    delimiter = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
    i = 1
    while i < len(clean):
        if delimiter.fullmatch(clean[i]) and clean[i - 1].strip() and "|" in clean[i - 1]:
            content[i - 1] = content[i] = ""
            i += 1
            while i < len(clean) and clean[i].strip() and "|" in clean[i]:
                content[i] = ""
                i += 1
        else:
            i += 1
    paragraph: list[tuple[int, str]] = []

    def flush() -> None:
        if not paragraph:
            return
        text = " ".join(line.strip() for _, line in paragraph)
        positions = []
        offset = 0
        for number, line in paragraph:
            positions.append((offset, number))
            offset += len(line.strip()) + 1
        for match in re.finditer(r"\S.*?(?:[.!?。！？](?=\s|$)|$)", text):
            sentence = match.group()
            words = len(sentence.split())
            if words > 25 or len(sentence) > 200:
                number = next(n for pos, n in reversed(positions) if pos <= match.start())
                warnings.append((number, f"sentence {words} words, {len(sentence)} chars"))
        paragraph.clear()

    for number, line in enumerate(content, 1):
        if not line.strip() or HEADING.match(line) or line.lstrip().startswith("|"):
            flush()
        else:
            paragraph.append((number, line))
    flush()
    if summary and LINK not in "\n".join(summary):
        body = "\n".join(content[end:])
        body = re.sub(r"\]\([^\n)]*\)", "]", body)
        body = re.sub(r"\b\w+://[^\s<>]+", "", body)
        for term in terms:
            pattern = r"(?<!\w)" if term[0].isalnum() or term[0] == "_" else ""
            pattern += re.escape(term)
            pattern += r"(?!\w)" if term[-1].isalnum() or term[-1] == "_" else ""
            if re.search(pattern, body):
                failures.append(f"term before glossary link: {term}")
    return failures, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="check-docs-readability")
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    contracts = args.root / "contracts"
    if not args.root.is_dir() or not contracts.is_dir():
        print("check-docs-readability: invalid root or missing contracts", file=sys.stderr)
        return 2
    failures = warnings = 0
    try:
        path = contracts / "glossary.md"
        if not path.is_file():
            print("FAIL contracts/glossary.md: missing glossary")
            failures += 1
            entries = []
        else:
            entries = glossary(path.read_text(encoding="utf-8").splitlines())
            if not entries:
                print("FAIL contracts/glossary.md: no terms defined")
                failures += 1
        for term, defined in entries:
            if not defined:
                print(f"FAIL contracts/glossary.md: empty definition: {term}")
                failures += 1
        for path in sorted(contracts.glob("*.md")):
            if path.name == "glossary.md":
                continue
            bad, warn = inspect(
                path.read_text(encoding="utf-8").splitlines(), [t for t, _ in entries]
            )
            for message in bad:
                print(f"FAIL contracts/{path.name}: {message}")
            for line, message in warn:
                print(f"WARN contracts/{path.name}:{line}: {message}")
            failures += len(bad)
            warnings += len(warn)
    except (OSError, UnicodeError) as exc:
        print(f"check-docs-readability: {exc}", file=sys.stderr)
        return 2
    print(f"check-docs-readability: FAIL={failures} WARN={warnings}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
