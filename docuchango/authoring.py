"""Authoring rules for requirement documents: records, structure, and pinned links.

Three opt-in rule families, configured per document type in docs-project.yaml:

* ``records`` (REC-001 .. REC-006): typed semantic record IDs such as
  ``ac-run-cancel-race``. Each ID is ``<type>-<token>-<slug>``. The token names
  the owning document's area, read from a frontmatter field or a registry file.
  Criteria must cite the record types they trace to, and every journey and
  requirement must be covered by a criterion.
* ``structure`` (STR-001 .. STR-003): required sections in order, a word
  ceiling that includes text inside sibling SVG figures, and a figure limit.
* ``pinned_links`` (LNK-012): links to source hosts must name a full commit SHA.

Parsing works on lines masked by :func:`docuchango.markdown.mask_code`, so IDs
inside code are never records. Every rule reports and never fixes: inventing a
missing requirement or renaming an ID is an authoring decision.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

#: Words as the PRD audits count them: hyphenated and apostrophe compounds count once.
WORD_RE = re.compile(r"\b\w+(?:[-'’]\w+)*\b")
_SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
_TABLE_ROW_RE = re.compile(r"^\s*\|(.*)\|\s*$")
_TABLE_SEPARATOR_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_AUTOLINK_RE = re.compile(r"<(https?://[^>\s]+)>")
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_SHA_RE = re.compile(r"[0-9a-f]{40}")
_SVG_TEXT_TAGS = {"{http://www.w3.org/2000/svg}text", "{http://www.w3.org/2000/svg}foreignObject"}


# --------------------------------------------------------------------------- records


@dataclass
class Record:
    """One defined record: where it is defined and what its definition cites."""

    id: str
    type: str
    line: int
    cites: list[str] = field(default_factory=list)


@dataclass
class RecordTrace:
    records: dict[str, list[Record]] = field(default_factory=dict)
    legacy: list[tuple[int, str]] = field(default_factory=list)


def _record_body(types: list[str]) -> str:
    alternatives = "|".join(re.escape(t) for t in sorted(types, key=len, reverse=True))
    return rf"(?:{alternatives})-[a-z0-9]+-{_SLUG}"


def record_id_re(types: list[str]) -> re.Pattern[str]:
    """Any typed record ID, for definitions and citations."""
    return re.compile(rf"(?<![A-Za-z0-9_-])({_record_body(types)})(?![A-Za-z0-9_-])")


def parse_records(lines: list[str], types: list[str], legacy_pattern: str | None = None) -> RecordTrace:
    """Read record definitions from masked lines.

    A definition is a paragraph or list item that starts with ``<id>:``, or a
    table row whose first cell starts with an ID. The rest of that line, or of
    that row, is the definition's citations. A trace row may also name its
    links in the first cell: ``| ac-x / req-a, req-b | jny-a | text |``.
    """
    any_id = record_id_re(types)
    paragraph = re.compile(rf"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(?:\*\*)?({_record_body(types)})(?:\*\*)?\s*:")
    legacy = re.compile(legacy_pattern) if legacy_pattern else None
    trace = RecordTrace()
    for number, line in enumerate(lines, start=1):
        if legacy:
            trace.legacy.extend((number, m.group(0)) for m in legacy.finditer(line))
        row = _TABLE_ROW_RE.match(line)
        if row and not _TABLE_SEPARATOR_RE.match(line):
            cells = [c.strip(" *_`") for c in row.group(1).split("|")]
            first = any_id.match(cells[0]) if cells else None
            if not first:
                continue
            rid = first.group(1)
            rest = cells[0][first.end() :] + " | " + " | ".join(cells[1:])
        else:
            match = paragraph.match(line)
            if not match:
                continue
            rid = match.group(1)
            rest = line[match.end() :]
        cites = [m.group(1) for m in any_id.finditer(rest)]
        trace.records.setdefault(rid, []).append(Record(rid, rid.split("-", 1)[0], number, cites))
    return trace


def registry_tokens(path: Path) -> dict[str, str]:
    """Map document path (relative to the registry) to area token.

    The registry is YAML with ``areas: {<name>: {token: <t>, prd: <path>}}``.
    The document key may also be spelled ``path`` or ``doc``.
    """
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    result = {}
    for meta in (data.get("areas") or {}).values():
        if isinstance(meta, dict) and meta.get("token"):
            target = meta.get("prd") or meta.get("path") or meta.get("doc")
            if target:
                result[str(target)] = str(meta["token"])
    return result


def registry_retired(path: Path) -> set[str]:
    """IDs the registry lists under ``retired`` and that must never be defined again."""
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {str(x) for x in data.get("retired") or []}


# --------------------------------------------------------------------------- structure


def headings(lines: list[str], level: int) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for number, line in enumerate(lines, start=1):
        match = _HEADING_RE.match(line)
        if match and len(match.group(1)) == level:
            found.append((number, match.group(2).strip()))
    return found


def section_problem(found: list[str], required: list[str]) -> str:
    """Compare section titles with the required order.

    A required entry ``A + B`` accepts either the single heading ``A and B`` or
    the two consecutive headings ``A`` and ``B``.
    """
    expected: list[list[str]] = [[]]
    for entry in required:
        parts = [p.strip() for p in entry.split("+")]
        options = [[" and ".join(parts)], parts] if len(parts) > 1 else [parts]
        expected = [e + o for e in expected for o in options]
    if any(found == e for e in expected):
        return ""
    return "sections are [" + ", ".join(found) + "]; expected [" + ", ".join(required) + "] in that order"


def visible_text(lines: list[str], stop_headings: tuple[str, ...] = ("references", "bibliography")) -> str:
    """Text a reader sees: link text, not URLs; no HTML tags; stops at a references section."""
    out = []
    for line in lines:
        heading = _HEADING_RE.match(line)
        if heading and heading.group(2).strip().lower() in stop_headings:
            break
        if _TABLE_SEPARATOR_RE.match(line):
            continue
        text = _IMAGE_RE.sub(lambda m: m.group(1), line)
        text = _LINK_RE.sub(lambda m: m.group(1), text)
        text = _AUTOLINK_RE.sub(lambda m: m.group(1), text)
        text = _HTML_TAG_RE.sub(" ", text)
        out.append(text.lstrip("#>|-*+ ").replace("|", " "))
    return " ".join(out)


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def images(lines: list[str]) -> list[tuple[int, str]]:
    return [(n, m.group(2)) for n, line in enumerate(lines, start=1) for m in _IMAGE_RE.finditer(line)]


def sibling_svg(image: Path) -> Path:
    """``fig@2x.png`` and ``fig.png`` both count the labels of ``fig.svg``."""
    return image.with_name(re.sub(r"@\dx$", "", image.stem) + ".svg")


def svg_words(path: Path) -> int:
    """Words in an SVG's text elements. A DTD or entity declaration is refused, not expanded."""
    source = path.read_text(encoding="utf-8")
    if "<!DOCTYPE" in source or "<!ENTITY" in source:
        raise ValueError(f"{path.name} declares a DTD or entity; refusing to parse it")
    root = ET.fromstring(source)  # noqa: S314 - DTDs and entities are rejected above
    return sum(word_count(" ".join(element.itertext())) for element in root.iter() if element.tag in _SVG_TEXT_TAGS)


# --------------------------------------------------------------------------- pinned links


def pin_problem(target: str, hosts: list[str]) -> str:
    """A source link on a pinned host must name a 40-character commit SHA."""
    url = urlsplit(target)
    if url.hostname not in hosts:
        return ""
    parts = url.path.strip("/").split("/")
    is_source = len(parts) >= 3 and parts[2] in {"blob", "tree", "raw", "commit"}
    if is_source and (len(parts) < 4 or not _SHA_RE.fullmatch(parts[3])):
        ref = parts[3] if len(parts) > 3 else ""
        return f"names '{ref}', not a full 40-character commit SHA"
    return ""


def link_targets(lines: list[str]) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for number, line in enumerate(lines, start=1):
        for pattern in (_LINK_RE, _IMAGE_RE):
            found.extend((number, m.group(2)) for m in pattern.finditer(line))
        found.extend((number, m.group(1)) for m in _AUTOLINK_RE.finditer(line))
    return found
