"""Auto-fixes for frontmatter validation issues.

This module provides fixes for common frontmatter problems:
- Invalid status values (converts to valid values for document type)
- Invalid date formats (converts to ISO 8601)
- Missing frontmatter blocks (adds template frontmatter)
- Placeholder ``project_id`` values (FM-010)
"""

import re
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any

import frontmatter

from docuchango.fixes.tags import normalize_tag
from docuchango.fixes.whitespace import ensure_required_fields, normalize_empty_values, trim_string_values
from docuchango.fixes.yaml_utils import dumps as frontmatter_dumps
from docuchango.markdown import (
    HeadingSpacingIssue,
    blank_line_fix_message,
    collapse_blank_lines,
    fix_heading_spacing,
    frontmatter_body_bounds,
    heading_spacing_fix_message,
)
from docuchango.text_io import (
    FMT_012_FIX_MESSAGE,
    carriage_return_lines,
    line_ending_fix_message,
    read_document,
    read_text,
    write_text,
)

# The ``project_id`` value that ``docuchango init`` and every bundled template
# ship with. FM-010 treats it, and an empty value, as "never filled in" and
# rewrites it to the governing config's project.id; any other mismatch may be
# deliberate and is only reported.
PROJECT_ID_PLACEHOLDER = "my-project"

# Valid status values by document type
VALID_STATUSES = {
    "adr": ["Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"],
    "rfc": ["Draft", "Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"],
    "prd": ["Draft", "In Review", "Approved", "In Progress", "Completed", "Cancelled"],
}

# Common status value mappings (incorrect -> correct)
STATUS_MAPPINGS = {
    "adr": {
        "proposed": "Proposed",
        "accepted": "Accepted",
        "rejected": "Rejected",
        "implemented": "Implemented",
        "deprecated": "Deprecated",
        "superseded": "Superseded",
        "draft": "Proposed",
        "pending": "Proposed",
        "active": "Accepted",
        "done": "Accepted",
        "retired": "Deprecated",
        "replaced": "Superseded",
    },
    "rfc": {
        "draft": "Draft",
        "proposed": "Proposed",
        "accepted": "Accepted",
        "rejected": "Rejected",
        "implemented": "Implemented",
        "deprecated": "Deprecated",
        "superseded": "Superseded",
        "pending": "Proposed",
        "review": "Proposed",
        "in review": "Proposed",
        "approved": "Accepted",
        "done": "Implemented",
        "retired": "Deprecated",
        "replaced": "Superseded",
    },
    "prd": {
        "draft": "Draft",
        "in review": "In Review",
        "approved": "Approved",
        "in progress": "In Progress",
        "completed": "Completed",
        "cancelled": "Cancelled",
        "proposed": "Draft",
        "review": "In Review",
        "active": "In Progress",
        "done": "Completed",
        "closed": "Completed",
    },
}


def get_doc_type(file_path: Path) -> str | None:
    """Infer document type from the folder names in a file path.

    This is the fallback used when no docs-project.yaml claims the file. Use
    :func:`resolve_doc_type` instead wherever the configured schema is known.

    Args:
        file_path: Path to the document

    Returns:
        Document type ('adr', 'rfc', 'memo', 'prd') or None
    """
    parts = file_path.parts
    for part in parts:
        part_lower = part.lower()
        if part_lower in ["adr", "rfcs", "memos", "prd"]:
            if part_lower == "rfcs":
                return "rfc"
            if part_lower == "memos":
                return "memo"
            return part_lower
    return None


def resolve_doc_type(file_path: Path, schema: str | None = None) -> str | None:
    """Resolve the document type that shapes frontmatter fixes.

    Args:
        file_path: Path to the document
        schema: The ``schema`` of the ``structure.doc_types`` entry in
            docs-project.yaml (or a sub-project config) that owns this file,
            when a config claims it. The configured schema always wins over the
            folder-name heuristic, so a folder named ``adr`` bound to
            ``schema: generic`` is fixed as a generic document, and a folder
            named ``decisions`` bound to ``schema: adr`` is fixed as an ADR.

    Returns:
        Document type ('adr', 'rfc', 'memo', 'prd' or 'generic'), or None when
        no config applies and the folder name is not one of the standard names.
    """
    if schema:
        return schema
    return get_doc_type(file_path)


def fix_status_value(file_path: Path, dry_run: bool = False, schema: str | None = None) -> tuple[bool, str]:
    """Fix invalid status values in frontmatter.

    Args:
        file_path: Path to the markdown file
        dry_run: If True, don't write changes
        schema: Configured schema for this file, if any (see resolve_doc_type)

    Returns:
        Tuple of (changed, message)
    """
    try:
        content = read_text(file_path)
        post = frontmatter.loads(content)

        if "status" not in post.metadata:
            return False, "No status field found"

        doc_type = resolve_doc_type(file_path, schema)
        if not doc_type:
            return False, "Could not determine document type"

        status = post.metadata["status"]
        if not isinstance(status, str):
            return False, f"Status is not a string: {type(status)}"

        # Skip empty strings
        if not status.strip():
            return False, "Status is empty"

        # Check if already valid
        valid_statuses = VALID_STATUSES.get(doc_type, [])
        if not valid_statuses:
            return False, f"No status validation configured for document type '{doc_type}'"
        if status in valid_statuses:
            return False, "Status already valid"

        # Try to map to valid status
        mappings = STATUS_MAPPINGS.get(doc_type, {})
        status_lower = status.lower().strip()

        # Direct mapping
        if status_lower in mappings:
            new_status = mappings[status_lower]
            post.metadata["status"] = new_status

            if not dry_run:
                write_text(file_path, frontmatter_dumps(post))

            return True, f"Changed status from '{status}' to '{new_status}'"

        # Try fuzzy matching
        for key, value in mappings.items():
            if key in status_lower or status_lower in key:
                post.metadata["status"] = value

                if not dry_run:
                    write_text(file_path, frontmatter_dumps(post))

                return True, f"Changed status from '{status}' to '{value}'"

        return False, f"No mapping found for status '{status}'"

    except Exception as e:
        return False, f"Error processing file: {e}"


def _raw_frontmatter_lines(content: str) -> list[str]:
    """The raw lines between the frontmatter delimiters, or ``[]`` without a block.

    Uses the delimiter rule the validator and python-frontmatter share, so a
    ``---`` inside a value (``title: "a --- b"``) does not end the block and a
    delimiter with trailing whitespace still does. Leading blank lines are
    skipped, as python-frontmatter strips the document before parsing; this
    lookup only reads, so it may follow the parser that far.
    """
    lines = content.lstrip().splitlines()
    bounds = frontmatter_body_bounds(lines)
    if bounds is None:
        return []
    start, end = bounds
    return lines[start:end]


def fix_date_format(file_path: Path, dry_run: bool = False) -> tuple[bool, str]:
    """Fix invalid date formats to ISO 8601 (YYYY-MM-DD).

    Args:
        file_path: Path to the markdown file
        dry_run: If True, don't write changes

    Returns:
        Tuple of (changed, message)
    """
    try:
        content = read_text(file_path)
        post = frontmatter.loads(content)

        # Check for date or created field
        date_field = None
        if "date" in post.metadata:
            date_field = "date"
        elif "created" in post.metadata:
            date_field = "created"
        else:
            return False, "No date field found"

        date_value = post.metadata[date_field]

        # Native date/datetime objects from PyYAML indicate the YAML value was
        # unquoted, but it may not be in canonical format (e.g. PyYAML also
        # parses space-separated or +00:00 offset timestamps into datetime).
        # Read the raw frontmatter line to check if it's already canonical.
        if isinstance(date_value, datetime) or (hasattr(date_value, "strftime") and hasattr(date_value, "year")):
            # Check the raw YAML to see if the value is already canonical
            raw_lines = _raw_frontmatter_lines(content)
            raw_value = None
            for line in raw_lines:
                if line.startswith(f"{date_field}:"):
                    raw_value = line.split(":", 1)[1].strip()
                    break

            # Canonical formats: YYYY-MM-DD, YYYY-MM-DDTHH:MM:SS, or YYYY-MM-DDTHH:MM:SSZ
            canonical_re = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z?)?$")
            if raw_value and canonical_re.match(raw_value):
                return False, "Date already in ISO 8601 format"

            # Non-canonical: re-serialize to normalize the format
            if not dry_run:
                write_text(file_path, frontmatter_dumps(post))

            if isinstance(date_value, datetime):
                normalized = (
                    date_value.strftime("%Y-%m-%dT%H:%M:%SZ") if date_value.tzinfo else date_value.strftime("%Y-%m-%d")
                )
            else:
                normalized = str(date_value)  # date objects have ISO format __str__
            return True, f"Normalized date object to canonical format: {normalized}"

        if not isinstance(date_value, str):
            return False, f"Date is not a string or date object: {type(date_value)}"

        # Check if already ISO 8601 string (e.g. from a quoted value)
        # Accepts: YYYY-MM-DD, YYYY-MM-DDTHH:MM:SS, YYYY-MM-DDTHH:MM:SSZ,
        # and YYYY-MM-DDTHH:MM:SS+HH:MM / -HH:MM offsets
        if re.match(
            r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})?)?$",
            date_value,
        ):
            return False, "Date already in ISO 8601 format"

        # Try various date formats
        formats = [
            "%Y/%m/%d",  # 2025/01/26
            "%d/%m/%Y",  # 26/01/2025
            "%m/%d/%Y",  # 01/26/2025
            "%Y.%m.%d",  # 2025.01.26
            "%d.%m.%Y",  # 26.01.2025
            "%B %d, %Y",  # January 26, 2025
            "%b %d, %Y",  # Jan 26, 2025
            "%d %B %Y",  # 26 January 2025
            "%d %b %Y",  # 26 Jan 2025
        ]

        for fmt in formats:
            try:
                parsed_date = datetime.strptime(date_value, fmt)
                iso_date = parsed_date.strftime("%Y-%m-%d")
                post.metadata[date_field] = iso_date

                if not dry_run:
                    write_text(file_path, frontmatter_dumps(post))

                return True, f"Converted date from '{date_value}' to '{iso_date}'"
            except ValueError:
                continue

        return False, f"Could not parse date: '{date_value}'"

    except Exception as e:
        return False, f"Error processing file: {e}"


def add_missing_frontmatter(
    file_path: Path,
    dry_run: bool = False,
    schema: str | None = None,
    project_id: str | None = None,
    content: str | None = None,
) -> tuple[bool, str]:
    """Add missing frontmatter block to a document.

    Args:
        file_path: Path to the markdown file
        dry_run: If True, don't write changes
        schema: Configured schema for this file, if any (see resolve_doc_type)
        project_id: ``project.id`` of the config that governs this file, used
            for the generated ``project_id`` (FM-010). Falls back to the
            ``my-project`` placeholder when no single config governs it.
        content: The document text to prepend the block to, when the caller has
            already read and repaired it (FMT-011 collapses blank lines before
            the frontmatter block is generated). Read from disk when omitted.

    Returns:
        Tuple of (changed, message)
    """
    try:
        if content is None:
            content = read_text(file_path)

        # Check if frontmatter already exists
        if content.strip().startswith("---"):
            return False, "Frontmatter already exists"

        doc_type = resolve_doc_type(file_path, schema)
        if not doc_type:
            return False, "Could not determine document type"

        filename = file_path.stem

        # Generate title from filename
        title_parts = filename.replace("-", " ").split()
        title = " ".join(word.capitalize() for word in title_parts)

        # Current date
        today = datetime.now().strftime("%Y-%m-%d")

        # Generate UUID
        doc_uuid = str(uuid.uuid4())

        # FM-010: seed project_id from the governing config so the generated
        # block does not have to be repaired by a second pass.
        block_project_id = project_id or PROJECT_ID_PLACEHOLDER

        if doc_type == "generic":
            # A generic lane has no id, no status and no per-type fields in its
            # schema, so the generated block carries only what
            # GenericDocFrontmatter requires plus the shared created/tags.
            generic_lines = [
                "---",
                f'title: "{title}"',
                f"created: {today}",
                "tags: []",
                f'project_id: "{block_project_id}"',
                f'doc_uuid: "{doc_uuid}"',
                "---",
            ]
            generic_block = "\n".join(generic_lines)
            generic_content = f"{generic_block}\n\n{content}"
            if not dry_run:
                write_text(file_path, generic_content)
            return True, f"Added generic frontmatter block with title '{title}'"

        # Extract ID from filename (e.g., "adr-001" from "adr-001-some-title.md").
        id_match = re.match(rf"^({doc_type})-(\d+)", filename, re.IGNORECASE)
        doc_id = f"{doc_type}-{int(id_match.group(2)):03d}" if id_match else f"{doc_type}-001"

        # Get default status for document type
        default_status = VALID_STATUSES.get(doc_type, ["Draft"])[0]

        # Build frontmatter template
        frontmatter_lines = [
            "---",
            f'id: "{doc_id}"',
            f'title: "{title}"',
            f"created: {today}",
            "tags: []",
            f'project_id: "{block_project_id}"',
            f'doc_uuid: "{doc_uuid}"',
        ]

        # Add document-type-specific fields
        if doc_type == "adr":
            frontmatter_lines.insert(3, f"status: {default_status}")
            frontmatter_lines.insert(-2, 'deciders: "Engineering Team"')
        elif doc_type == "rfc":
            frontmatter_lines.insert(3, f"status: {default_status}")
            frontmatter_lines.insert(-2, 'author: "Engineering Team"')
        elif doc_type == "memo":
            frontmatter_lines.insert(-2, 'author: "Engineering Team"')
        elif doc_type == "prd":
            frontmatter_lines.insert(3, f"status: {default_status}")
            frontmatter_lines.insert(-2, 'author: "Product Team"')
            frontmatter_lines.insert(-2, 'target_release: "TBD"')

        frontmatter_lines.append("---")
        frontmatter_block = "\n".join(frontmatter_lines)

        # Prepend frontmatter to content
        new_content = f"{frontmatter_block}\n\n{content}"

        if not dry_run:
            write_text(file_path, new_content)

        return True, f"Added frontmatter block with ID '{doc_id}'"

    except Exception as e:
        return False, f"Error processing file: {e}"


def fix_all_frontmatter(file_path: Path, dry_run: bool = False, schema: str | None = None) -> list[str]:
    """Apply all frontmatter fixes to a file.

    Args:
        file_path: Path to the markdown file
        dry_run: If True, don't write changes
        schema: Configured schema for this file, if any (see resolve_doc_type)

    Returns:
        List of messages describing changes made

    Raises:
        UnicodeDecodeError: If file contains binary content
        ValueError: If file is not a valid text file
    """
    messages = []

    # Check if file is readable as text
    try:
        read_text(file_path)
    except UnicodeDecodeError as e:
        raise ValueError(f"File contains binary content: {e}") from e

    # Try to add missing frontmatter first
    changed, msg = add_missing_frontmatter(file_path, dry_run, schema=schema)
    if changed:
        messages.append(f"✓ {msg}")

    # Fix status value
    changed, msg = fix_status_value(file_path, dry_run, schema=schema)
    if changed:
        messages.append(f"✓ {msg}")

    # Fix date format
    changed, msg = fix_date_format(file_path, dry_run)
    if changed:
        messages.append(f"✓ {msg}")

    return messages


def _fix_status_metadata(metadata: dict[str, Any], doc_type: str | None) -> str | None:
    """Normalize status in already-parsed metadata."""
    if "status" not in metadata:
        return None
    if not doc_type:
        return None

    status = metadata["status"]
    if not isinstance(status, str) or not status.strip():
        return None

    valid_statuses = VALID_STATUSES.get(doc_type, [])
    if status in valid_statuses:
        return None

    mappings = STATUS_MAPPINGS.get(doc_type, {})
    status_lower = status.lower().strip()
    if status_lower in mappings:
        new_status = mappings[status_lower]
        metadata["status"] = new_status
        return f"Changed status from '{status}' to '{new_status}'"

    for key, value in mappings.items():
        if key in status_lower or status_lower in key:
            metadata["status"] = value
            return f"Changed status from '{status}' to '{value}'"

    return None


def _fix_date_metadata(metadata: dict[str, Any], content: str) -> str | None:
    """Normalize date or created in already-parsed metadata."""
    if "date" in metadata:
        date_field = "date"
    elif "created" in metadata:
        date_field = "created"
    else:
        return None

    date_value = metadata[date_field]

    if isinstance(date_value, datetime | date):
        raw_lines = _raw_frontmatter_lines(content)
        raw_value = None
        for line in raw_lines:
            if line.startswith(f"{date_field}:"):
                raw_value = line.split(":", 1)[1].strip()
                break
        canonical_re = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z?)?$")
        if raw_value and canonical_re.match(raw_value):
            return None
        return f"Normalized {date_field} object to canonical format"

    if not isinstance(date_value, str):
        return None

    if re.match(
        r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})?)?$",
        date_value,
    ):
        return None

    formats = [
        "%Y/%m/%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%Y.%m.%d",
        "%d.%m.%Y",
        "%B %d, %Y",
        "%b %d, %Y",
        "%d %B %Y",
        "%d %b %Y",
    ]

    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_value, fmt)
        except ValueError:
            continue
        iso_date = parsed_date.strftime("%Y-%m-%d")
        metadata[date_field] = iso_date
        return f"Converted {date_field} from '{date_value}' to '{iso_date}'"

    return None


def _fix_project_id_metadata(metadata: dict[str, Any], project_id: str | None) -> str | None:
    """Fill in a placeholder or empty ``project_id`` from the config (FM-010).

    ``project_id`` is the ``project.id`` of the config that governs this file,
    or ``None`` when no single config does. Only a missing, empty or
    ``my-project`` value is rewritten: a different, non-placeholder value may
    be intentional, so it stays a report from ``check_project_ids``.
    """
    if not project_id:
        return None

    current = metadata.get("project_id")
    if isinstance(current, str) and current.strip() == project_id:
        return None

    if current is None or (isinstance(current, str) and not current.strip()):
        metadata["project_id"] = project_id
        return f"FM-010: Set project_id to '{project_id}' from the governing docs-project.yaml"

    if isinstance(current, str) and current.strip() == PROJECT_ID_PLACEHOLDER:
        metadata["project_id"] = project_id
        return f"FM-010: Replaced placeholder project_id '{PROJECT_ID_PLACEHOLDER}' with '{project_id}'"

    return None


def _fix_tags_metadata(metadata: dict[str, Any]) -> list[str]:
    """Normalize tags in already-parsed metadata."""
    messages = []
    if "tags" not in metadata:
        metadata["tags"] = []
        return ["FM-005: Added missing tags field (empty array)"]

    tags = metadata["tags"]
    if isinstance(tags, str):
        tags = [tags.strip()] if tags.strip() else []
        messages.append("FM-008: Converted string tags to array")
    if not isinstance(tags, list):
        return messages

    original_tags = tags.copy()
    normalized_tags = []
    for tag in tags:
        if not isinstance(tag, str):
            messages.append(f"FM-008: Skipped non-string tag: {tag}")
            continue
        normalized = normalize_tag(tag)
        if normalized:
            normalized_tags.append(normalized)

    unique_tags = []
    seen = set()
    for tag in normalized_tags:
        if tag not in seen:
            seen.add(tag)
            unique_tags.append(tag)

    sorted_tags = sorted(unique_tags)
    if sorted_tags != original_tags:
        if len(sorted_tags) < len(original_tags):
            messages.append(f"FM-008: Removed {len(original_tags) - len(sorted_tags)} duplicate/invalid tags")
        if sorted_tags != normalized_tags:
            messages.append("FM-008: Sorted tags alphabetically")
        if normalized_tags != original_tags:
            messages.append(f"FM-008: Normalized tags: {len(normalized_tags)} tags")
    metadata["tags"] = sorted_tags
    return messages


def fix_frontmatter_metadata(
    file_path: Path,
    dry_run: bool = False,
    schema: str | None = None,
    project_id: str | None = None,
    require_frontmatter: bool = True,
    enforce_heading_spacing: bool = False,
) -> tuple[bool, list[str]]:
    """Apply frontmatter metadata fixes with a single parse/write pass.

    ``schema`` is the schema configured for this file in docs-project.yaml, if
    any; it decides the document type instead of the folder-name heuristic.
    ``project_id`` is the ``project.id`` of the config that governs the file,
    used by FM-010 to replace a missing, empty or placeholder ``project_id``.
    """
    # FMT-010: read the bytes for carriage returns before the text read, which
    # translates them away. Every write below goes through `write_text`, so any
    # rewrite at all normalizes the file to LF.
    crlf_findings = carriage_return_lines(file_path)

    try:
        content, bom_removed = read_document(file_path)
    except UnicodeDecodeError as e:
        raise ValueError(f"File contains binary content: {e}") from e
    except Exception as e:
        return False, [f"Error reading file: {e}"]

    # FMT-011: collapse runs of blank lines before parsing, so the line numbers
    # in the messages are the ones FMT-002 reported for the file on disk and
    # both the re-serialized and the verbatim write below carry the repair.
    content, blank_runs = collapse_blank_lines(content)

    # FMT-013: opt-in blank lines before and after ATX headings (MD022).
    heading_issues: list[HeadingSpacingIssue] = []
    if enforce_heading_spacing:
        content, heading_issues = fix_heading_spacing(content)

    try:
        post = frontmatter.loads(content)
    except Exception as e:
        return False, [f"Error parsing frontmatter: {e}"]

    messages = []

    # FMT-012: a UTF-8 BOM hides the opening '---' from python-frontmatter, so
    # it is stripped before parsing and never written back.
    if bom_removed:
        messages.append(FMT_012_FIX_MESSAGE)

    if crlf_findings:
        messages.append(line_ending_fix_message(crlf_findings))

    messages.extend(blank_line_fix_message(run) for run in blank_runs)
    messages.extend(heading_spacing_fix_message(issue) for issue in heading_issues)

    # A BOM, a carriage return, a collapsed blank-line run or a heading spacing
    # repair is applied by rewriting the file at all, because `content` is
    # already normalized.
    rewrite_only = bom_removed or bool(crlf_findings) or bool(blank_runs) or bool(heading_issues)

    if not post.metadata:
        if not require_frontmatter and resolve_doc_type(file_path, schema) == "generic":
            if rewrite_only and not dry_run:
                write_text(file_path, content)
            return rewrite_only, (messages if rewrite_only else [])
        changed, message = add_missing_frontmatter(
            file_path, dry_run=dry_run, schema=schema, project_id=project_id, content=content
        )
        if changed:
            messages.append(message)
        elif rewrite_only and not dry_run:
            write_text(file_path, content)
        return (changed or rewrite_only), (messages if (changed or rewrite_only) else [])

    metadata = post.metadata.copy()
    original_metadata = metadata.copy()

    status_message = _fix_status_metadata(metadata, resolve_doc_type(file_path, schema))
    if status_message:
        messages.append(status_message)

    date_message = _fix_date_metadata(metadata, content)
    force_write = date_message is not None and metadata == original_metadata
    if date_message:
        messages.append(date_message)

    messages.extend(_fix_tags_metadata(metadata))

    metadata, trim_messages = trim_string_values(metadata)
    messages.extend(trim_messages)

    metadata, empty_messages = normalize_empty_values(metadata)
    messages.extend(empty_messages)

    # FM-010 runs before ensure_required_fields so a document that has no
    # project_id at all gets the governing config's ID rather than the
    # "my-project" placeholder that the required-field fixer would add.
    project_id_message = _fix_project_id_metadata(metadata, project_id)
    if project_id_message:
        messages.append(project_id_message)

    metadata, required_messages = ensure_required_fields(metadata)
    messages.extend(required_messages)

    changed = metadata != original_metadata or force_write
    if changed:
        post.metadata = metadata
        if not dry_run:
            write_text(file_path, frontmatter_dumps(post, original=content))
        return True, messages

    if rewrite_only:
        # Nothing else to repair: rewrite the original content without the BOM
        # and with LF line endings, leaving everything else byte-identical.
        if not dry_run:
            write_text(file_path, content)
        return True, messages

    return False, []
