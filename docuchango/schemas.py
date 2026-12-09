#!/usr/bin/env python3
"""Pydantic schemas for documentation frontmatter validation.

These schemas enforce consistent metadata across ADRs, RFCs, and Memos.
"""

import datetime
import inspect
import re
import typing
from collections.abc import Callable
from importlib.metadata import PackageNotFoundError, version
from pathlib import PurePosixPath
from typing import Any, Literal, cast
from urllib.parse import urlsplit

_eval_type_candidate = getattr(typing, "_eval_type", None)
_eval_type_parameters = inspect.signature(_eval_type_candidate).parameters if _eval_type_candidate is not None else {}
if "type_params" in _eval_type_parameters and "prefer_fwd_module" not in _eval_type_parameters:
    _eval_type = cast(Callable[..., Any], _eval_type_candidate)

    def _eval_type_compat(
        t: Any,
        globalns: dict[str, Any] | None,
        localns: dict[str, Any] | None,
        type_params: Any = None,
        *,
        prefer_fwd_module: bool = False,
        **kwargs: Any,
    ) -> Any:
        _ = prefer_fwd_module
        return _eval_type(t, globalns, localns, type_params, **kwargs)

    typing._eval_type = _eval_type_compat  # type: ignore[attr-defined]

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator  # noqa: E402

try:
    CURRENT_DOCUCHANGO_VERSION = version("docuchango")
except PackageNotFoundError:
    CURRENT_DOCUCHANGO_VERSION = "0.0.0.dev0"


class RecordRules(BaseModel):
    """Typed semantic record IDs inside a document body (REC-001..REC-006)."""

    model_config = ConfigDict(extra="forbid")

    types: dict[str, Literal["journey", "requirement", "criterion", "clause", "other"]] = Field(
        description="Record type prefix -> role, e.g. {jny: journey, req: requirement, ac: criterion}",
    )
    token_field: str | None = Field(
        default="area",
        description="Frontmatter field that holds the document's area token. The registry is used when it is absent.",
    )
    registry: str | None = Field(
        default=None,
        description=(
            "YAML file (relative to docs-project.yaml) with areas: {name: {token, prd: <path>}} and an "
            "optional retired: [ids] list. Paths are relative to the registry file."
        ),
    )
    legacy_pattern: str | None = Field(
        default=None,
        description="Regex for retired positional IDs that must not appear in the body (REC-003), e.g. \\b(?:AC|R|J)[1-9]\\d*\\b",
    )
    criterion_links: list[str] = Field(
        default_factory=list,
        description="Record type prefixes that every criterion definition must cite at least once (REC-005).",
    )
    covered: list[str] = Field(
        default_factory=list,
        description="Record type prefixes that must be cited by at least one criterion in the same document (REC-006).",
    )


class LayoutRules(BaseModel):
    """Required sections and size limits (STR-001..STR-003)."""

    model_config = ConfigDict(extra="forbid")

    sections: list[str] = Field(
        default_factory=list,
        description="Required section titles in order. 'A + B' also accepts one heading 'A and B'.",
    )
    section_level: int = Field(default=3, ge=1, le=6, description="Heading level of the required sections.")
    max_words: int | None = Field(
        default=None,
        description="Word ceiling for visible prose plus text in each embedded figure's sibling SVG.",
    )
    max_figures: int | None = Field(default=None, description="Maximum embedded images.")
    count_figure_text: bool = Field(
        default=True, description="Count <text> in the sibling SVG of each embedded image toward max_words."
    )
    exempt_pattern: str | None = Field(
        default=None,
        description="Regex; a document with a body line that matches is exempt from STR-001..003 (e.g. a redirect stub).",
    )


class PinnedLinkRules(BaseModel):
    """Source links that must name a full commit SHA (LNK-012)."""

    model_config = ConfigDict(extra="forbid")

    hosts: list[str] = Field(description="Hosts whose blob/tree/raw links must use a 40-character SHA.")


class DocTypeConfig(BaseModel):
    """Configuration for a single document type in docs-project.yaml.

    This enables mixed document schemas in monorepos, including:
    - numeric-prefix formats (e.g., adr-001-...)
    - non-numeric formats (e.g., prfaq-why-now.md)
    - custom folders per document type
    - custom schema binding (adr/rfc/memo/prd/generic)
    """

    folders: list[str] = Field(
        default_factory=list,
        description="Folders (relative to config file directory) containing this document type",
    )
    filename_pattern: str | None = Field(
        default=None,
        description="Optional regex enforced against file names (not full paths)",
    )
    enforce_filename_pattern: bool = Field(
        default=True,
        description="Whether filename_pattern should be enforced when provided",
    )
    require_frontmatter: bool = Field(
        default=True,
        description=(
            "Whether documents in this lane must include YAML frontmatter. "
            "Set false for plain-Markdown generic lanes in mixed-schema repos."
        ),
    )
    naming_standard: str | None = Field(
        default=None,
        description="Named naming standard to apply to document names (e.g., 'kebab-case', 'snake_case', 'date-numeric'). Overrides filename_pattern if both are set.",
    )
    scan_subfolders: bool | None = Field(
        default=None,
        description=(
            "Whether Markdown files nested in subfolders of this type's folders are scanned with the "
            "same id/uuid/link/filename rules as top-level files. Overrides structure.scan_subfolders "
            "for this document type when set; leave unset to use the structure-level default."
        ),
    )
    report_numbering_gaps: bool = Field(
        default=False,
        description=(
            "Whether ID-010 reports the numbers missing between the lowest and highest id of this "
            "document type within the project that owns the documents. Gaps are often deliberate "
            "(a withdrawn proposal), so this is opt-in and defaults to false."
        ),
    )
    check_traceability: bool = Field(
        default=False,
        description=(
            "Whether TRC-001..TRC-005 check the FR/NFR/AC IDs of this document type: references that "
            "no linked requirements document defines, duplicate definitions, coverage rows without a "
            "disposition, criteria no implementer claims, and requirements no criterion tests. Any opted-in "
            "document may define IDs; opt in the PRD/FRD and RFC types together. Defaults to false."
        ),
    )
    records: RecordRules | None = Field(default=None, description="Opt-in typed record ID rules (REC-001..006)")
    layout: LayoutRules | None = Field(default=None, description="Opt-in section and size rules (STR-001..003)")
    pinned_links: PinnedLinkRules | None = Field(default=None, description="Opt-in commit-pinned links (LNK-012)")
    model_config = ConfigDict(populate_by_name=True)

    frontmatter_schema: Literal["adr", "rfc", "memo", "prd", "generic"] = Field(
        alias="schema",
        default="generic",
        description="Frontmatter schema to validate against for this document type",
    )


class DocsProjectStructure(BaseModel):
    """Schema for docs-project.yaml structure configuration.

    Defines the directory structure for different document types.
    All paths are relative to the docs-cms directory.
    """

    adr_dir: str = Field(
        default="adr",
        description="Directory containing Architecture Decision Records (default: 'adr')",
    )
    rfc_dir: str = Field(
        default="rfcs",
        description="Directory containing Request for Comments documents (default: 'rfcs')",
    )
    memo_dir: str = Field(
        default="memos",
        description="Directory containing technical memos (default: 'memos')",
    )
    prd_dir: str = Field(
        default="prd",
        description="Directory containing Product Requirements Documents (default: 'prd')",
    )
    template_dir: str = Field(
        default="templates",
        description="Directory containing document templates (default: 'templates')",
    )
    document_folders: list[str] = Field(
        default_factory=lambda: ["adr", "rfcs", "memos", "prd"],
        description="List of folders to scan for documents. Override to customize which folders are validated. Default: ['adr', 'rfcs', 'memos', 'prd']",
    )
    docs_roots: list[str] = Field(
        default_factory=lambda: ["."],
        description=(
            "Optional list of roots (relative to the config file directory) to scan for folders. "
            "Document folders - both doc_types folders and the legacy adr_dir/rfc_dir/memo_dir/prd_dir "
            "folders - are resolved under every root. Useful for monorepos."
        ),
    )
    scan_subfolders: bool = Field(
        default=False,
        description=(
            "Whether Markdown files nested in subfolders of adr_dir/rfc_dir/memo_dir/prd_dir (and of "
            "any doc_types folder that does not set its own scan_subfolders) are scanned with the same "
            "id/uuid/link/filename rules as top-level files. Default: false, so nested files (for "
            "example adr/archive/ or rfcs/2024/) are treated as support material and skipped, matching "
            "the historical behavior."
        ),
    )
    doc_types: dict[str, DocTypeConfig] | None = Field(
        default=None,
        description=(
            "Optional custom document type map for mixed-schema repositories. "
            "When provided, this takes precedence over adr_dir/rfc_dir/memo_dir/prd_dir."
        ),
    )
    naming_standards: dict[str, str] | None = Field(
        default=None,
        description=(
            "Named naming standards that can be referenced by doc_types. "
            "Keys are standard names (e.g., 'kebab-case', 'snake_case'), values are regex patterns. "
            "Example: {'kebab-case': '^[a-z0-9]+(-[a-z0-9]+)*\\.md$', 'date-numeric': '^\\d{4}-\\d{2}-\\d{2}-.+\\.md$'}"
        ),
    )

    def effective_docs_roots(self) -> list[str]:
        """Docs roots to scan, falling back to the config's own directory.

        An empty or unset ``docs_roots`` means "just the directory holding the
        config", which keeps a plain single-root layout working unchanged.
        """
        return list(self.docs_roots) or ["."]

    @staticmethod
    def folder_under_root(docs_root: str, folder: str) -> str:
        """Return ``folder`` expressed relative to ``docs_root``.

        Document folders are resolved under every docs root. A folder that is
        already written with its docs root as a prefix (``docs_roots: [docs]``
        with ``adr_dir: docs/adr``) must not have the root applied twice, so
        the shared prefix is stripped instead.
        """
        root_parts = tuple(part for part in PurePosixPath(docs_root.replace("\\", "/")).parts if part != ".")
        folder_parts = tuple(part for part in PurePosixPath(folder.replace("\\", "/")).parts if part != ".")
        if root_parts and folder_parts[: len(root_parts)] == root_parts:
            remainder = folder_parts[len(root_parts) :]
            return str(PurePosixPath(*remainder)) if remainder else "."
        return folder

    def legacy_folder_bindings(self) -> list[tuple[str, str]]:
        """``(schema, folder)`` for each legacy typed folder that is scanned.

        Only folders listed in ``document_folders`` are returned, in
        ADR/RFC/memo/PRD order. Empty when ``doc_types`` is configured, since
        that map replaces the legacy fields.
        """
        if self.doc_types:
            return []
        return [
            (schema, folder)
            for schema, folder in (
                ("adr", self.adr_dir),
                ("rfc", self.rfc_dir),
                ("memo", self.memo_dir),
                ("prd", self.prd_dir),
            )
            if folder in self.document_folders
        ]

    def legacy_folder_schemas(self) -> dict[str, str | None]:
        """Every ``document_folders`` entry mapped to its legacy schema.

        A folder that no ``*_dir`` field binds maps to ``None``, so callers can
        still walk it without claiming a schema for it.
        """
        bindings = {folder: schema for schema, folder in self.legacy_folder_bindings()}
        return {folder: bindings.get(folder) for folder in self.document_folders}


class DocsProjectMetadata(BaseModel):
    """Schema for docs-project.yaml metadata section."""

    created: datetime.date = Field(..., description="Project creation date")
    maintainers: list[str] = Field(
        default_factory=list,
        description="List of project maintainers (teams or individuals)",
    )
    purpose: str | None = Field(
        None,
        description="Brief description of the project's documentation purpose",
    )


class DocsProjectInfo(BaseModel):
    """Schema for docs-project.yaml project information."""

    id: str = Field(
        ...,
        min_length=1,
        description="Unique project identifier (lowercase with hyphens)",
    )
    name: str = Field(
        ...,
        min_length=1,
        description="Human-readable project name",
    )
    description: str | None = Field(
        None,
        description="Brief project description",
    )
    repository_url: str | None = Field(
        None,
        description=(
            "Base URL under which this repository's file tree is served, used by LNK-011 to rewrite a "
            "link that leaves the repository root into an absolute repository URL. Point it at whatever "
            "serves the directory --repo-root names, for example "
            "'https://github.com/org/repo/blob/main'. Unset (the default) leaves those links as LNK-002 "
            "reports."
        ),
    )

    @field_validator("id")
    @classmethod
    def validate_id_format(cls, v: str) -> str:
        """Ensure project ID is lowercase with hyphens"""
        if not re.match(r"^[a-z0-9\-]+$", v):
            raise ValueError(f"Project ID must be lowercase with hyphens only. Got: {v}")
        return v

    @field_validator("repository_url")
    @classmethod
    def validate_repository_url(cls, v: str | None) -> str | None:
        """Ensure the repository URL is an absolute http(s) URL with a host.

        LNK-011 pastes a repository-relative path onto this value, so anything
        that is not an absolute URL - a bare host, an 'ssh://' or 'git@' clone
        URL, a local path - would produce a link that resolves nowhere. It is
        rejected at config-load time rather than silently ignored during a run.
        """
        if v is None:
            return v
        value = v.strip()
        if not value:
            raise ValueError("project.repository_url must not be empty. Remove the key or give it a URL.")
        parsed = urlsplit(value)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(
                f"project.repository_url must be an absolute http:// or https:// URL. Got: {v}. "
                "Example: https://github.com/org/repo/blob/main"
            )
        return value


class DocsProjectReadability(BaseModel):
    """Schema for readability configuration in docs-project.yaml.

    Controls readability analysis thresholds for documentation.
    All grade-level metrics are maximum allowed values (lower = easier).
    Flesch Reading Ease is minimum allowed value (higher = easier).
    """

    enabled: bool = Field(
        default=True,
        description="Enable/disable readability validation",
    )
    flesch_reading_ease_min: float | None = Field(
        default=60.0,
        description="Minimum Flesch Reading Ease score (0-100, higher = easier). 60+ = standard readability",
    )
    flesch_kincaid_grade_max: float | None = Field(
        default=10.0,
        description="Maximum Flesch-Kincaid grade level (lower = easier). 10 = 10th grade",
    )
    gunning_fog_max: float | None = Field(
        default=12.0,
        description="Maximum Gunning FOG index (lower = easier). 12 = high school senior",
    )
    smog_index_max: float | None = Field(
        default=12.0,
        description="Maximum SMOG index (lower = easier). 12 = high school senior",
    )
    automated_readability_index_max: float | None = Field(
        default=10.0,
        description="Maximum Automated Readability Index (lower = easier). 10 = 10th grade",
    )
    coleman_liau_index_max: float | None = Field(
        default=10.0,
        description="Maximum Coleman-Liau index (lower = easier). 10 = 10th grade",
    )
    dale_chall_max: float | None = Field(
        default=9.0,
        description="Maximum Dale-Chall score (lower = easier). 9.0 = college level",
    )
    min_paragraph_length: int = Field(
        default=100,
        description="Minimum paragraph length in characters to analyze",
    )

    def to_readability_config(self):  # type: ignore[no-untyped-def]
        """Convert to ReadabilityConfig for use with ReadabilityScorer.

        Returns:
            ReadabilityConfig with all fields mapped from this schema
        """
        from docuchango.readability import ReadabilityConfig

        return ReadabilityConfig(
            enabled=self.enabled,
            flesch_reading_ease_min=self.flesch_reading_ease_min,
            flesch_kincaid_grade_max=self.flesch_kincaid_grade_max,
            gunning_fog_max=self.gunning_fog_max,
            smog_index_max=self.smog_index_max,
            automated_readability_index_max=self.automated_readability_index_max,
            coleman_liau_index_max=self.coleman_liau_index_max,
            dale_chall_max=self.dale_chall_max,
            min_paragraph_length=self.min_paragraph_length,
        )


class DocsProjectFormatting(BaseModel):
    """Strict Markdown formatting rules in docs-project.yaml (opt-in)."""

    model_config = ConfigDict(extra="forbid")

    heading_spacing: bool = Field(
        default=False,
        description=(
            "Require and autofix blank lines before and after ATX headings (MD022, FMT-013). "
            "Defaults to false to preserve existing repositories."
        ),
    )


class DocsProjectSecurity(BaseModel):
    """Security controls for docs-project.yaml path resolution."""

    allow_external_paths: bool = Field(
        default=False,
        description=(
            "Allow configured document paths to resolve outside this docs-project.yaml directory. "
            "Keep false for normal projects; use subprojects to include other documentation roots."
        ),
    )


class DocsProjectIndexTimeBucket(BaseModel):
    """Time or milestone bucket rules for a document index."""

    cadence: Literal["weekly", "monthly", "quarterly", "yearly", "milestone"] = Field(
        ...,
        description="Bucket cadence for indexed documents",
    )
    field: str = Field(
        default="created",
        description="Target frontmatter field used to compute date buckets",
    )
    milestone_field: str = Field(
        default="milestone",
        description="Target frontmatter field used when cadence is milestone",
    )
    heading_level: int = Field(
        default=2,
        ge=1,
        le=6,
        description="Markdown heading level used for bucket headings",
    )
    heading_pattern: str | None = Field(
        default=None,
        description="Optional regex that bucket heading text must match",
    )


class DocsProjectIndex(BaseModel):
    """Configuration for a Markdown file that indexes other repository documents."""

    name: str = Field(..., min_length=1, description="Human-readable index name")
    path: str = Field(..., min_length=1, description="Index Markdown file, relative to docs-project.yaml")
    targets: list[str] = Field(
        default_factory=list,
        description="Glob patterns for Markdown files that must appear in the index",
    )
    require_all_targets: bool = Field(
        default=True,
        description="Require every target file to be linked from the index",
    )
    require_entries: bool = Field(
        default=True,
        description="Require the index to contain at least one Markdown link when targets exist",
    )
    allow_extra_links: bool = Field(
        default=True,
        description="Allow Markdown links to files outside the configured target set",
    )
    time_bucket: DocsProjectIndexTimeBucket | None = Field(
        default=None,
        description="Optional bucket discipline for release notes, milestone changelogs, and similar indexes",
    )


class DocsProjectSubproject(BaseModel):
    """Reference to another docs-project.yaml file, often in a git submodule."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(
        ...,
        min_length=1,
        description=(
            "Path to a subproject directory or docs-project.yaml file, relative to the parent docs-project.yaml"
        ),
    )

    @model_validator(mode="before")
    @classmethod
    def allow_string_reference(cls, data):  # type: ignore[no-untyped-def]
        if isinstance(data, str):
            return {"path": data}
        return data


class DocsProjectConfig(BaseModel):
    """Schema for docs-project.yaml configuration file.

    This is the main configuration file for a documentation project,
    defining project metadata, directory structure, and validation rules.
    """

    model_config = ConfigDict(extra="forbid")

    version: str = Field(
        default="1",
        description="docs-project.yaml schema version. Reserved for future config migrations.",
    )
    docuchango_version: str = Field(
        default=CURRENT_DOCUCHANGO_VERSION,
        description="Docuchango version that generated or last updated this config.",
    )
    project: DocsProjectInfo = Field(
        ...,
        description="Project information including ID, name, and description",
    )
    structure: DocsProjectStructure = Field(
        default_factory=DocsProjectStructure,
        description="Directory structure configuration for document types",
    )
    metadata: DocsProjectMetadata | None = Field(
        None,
        description="Additional project metadata",
    )
    readability: DocsProjectReadability = Field(
        default_factory=DocsProjectReadability,
        description="Readability analysis configuration and thresholds",
    )
    formatting: DocsProjectFormatting = Field(
        default_factory=DocsProjectFormatting,
        description="Opt-in strict Markdown formatting rules and autofixes",
    )
    security: DocsProjectSecurity = Field(
        default_factory=DocsProjectSecurity,
        description="Security controls for config-relative path resolution",
    )
    indexes: list[DocsProjectIndex] = Field(
        default_factory=list,
        description="Markdown index files with stricter content discipline",
    )
    subprojects: list[DocsProjectSubproject] = Field(
        default_factory=list,
        description="Additional docs projects to load, relative to this config file. Useful for git submodules.",
    )


class ADRFrontmatter(BaseModel):
    """Schema for Architecture Decision Record frontmatter.

    REQUIRED FIELDS (all must be present):
    - title: Title without ADR prefix (e.g., "Use Rust for Proxy"). ID displayed by sidebar.
    - status: Current state (Proposed/Accepted/Rejected/Implemented/Deprecated/Superseded)
    - created: Date ADR was first created in ISO 8601 format (YYYY-MM-DD)
    - deciders: Person or team who made the decision (e.g., "Core Team", "Platform Team")
    - tags: List of lowercase hyphenated tags for categorization
    - id: Lowercase identifier matching filename (e.g., "adr-001" for ADR-001-rust-proxy.md)
    - project_id: Project identifier from docs-project.yaml (e.g., "my-project")
    - doc_uuid: Unique identifier for backend tracking (UUID v4 format)

    DEPRECATED FIELDS (supported for backwards compatibility):
    - date: Legacy field, use 'created' instead. Will be auto-migrated.
    - updated: No longer stored. Derive from git history with: git log -1 --format=%aI <file>
    """

    title: str = Field(
        ...,
        min_length=10,
        description="ADR title without prefix (e.g., 'Use Rust for Proxy'). The ID prefix is in the 'id' field and displayed by sidebar.",
    )
    status: Literal["Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"] = Field(
        ...,
        description=(
            "Decision status. One of: Proposed (draft), Accepted (approved), "
            "Rejected (declined), Implemented (completed), Deprecated (no longer "
            "recommended), Superseded (replaced by another ADR)"
        ),
    )
    created: datetime.datetime | datetime.date | str = Field(
        ...,
        description="DateTime ADR was first created in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ). Do not change after initial creation",
    )
    deciders: str = Field(
        ..., description="Who made the decision. Use team name (e.g., 'Core Team') or individual name"
    )
    tags: list[str] = Field(
        default_factory=list,
        description="List of lowercase, hyphenated tags (e.g., ['architecture', 'backend', 'security'])",
    )
    id: str = Field(
        ...,
        description="Lowercase ID matching filename format: 'adr-XXX' for standard ADRs (e.g., 'adr-001'), or 'adr-XXX-aNN' for amendments (e.g., 'adr-026-a1')",
    )
    project_id: str = Field(
        ...,
        description="Project identifier from docs-project.yaml. Must match configured project ID (e.g., 'my-project')",
    )
    doc_uuid: str = Field(
        ...,
        description="Unique identifier for backend tracking. Must be valid UUID v4 format. Generated automatically by migration script",
    )

    # Title validator removed - titles should NOT include prefix (e.g., "ADR-001:")
    # The ID prefix is in the 'id' field and displayed by the sidebar presentation layer

    @field_validator("tags")
    @classmethod
    def validate_tags_format(cls, v: list[str]) -> list[str]:
        """Ensure tags are lowercase and hyphenated"""
        for tag in v:
            if not re.match(r"^[a-z0-9\-]+$", tag):
                raise ValueError(
                    f"Invalid tag '{tag}' - tags must be lowercase with hyphens only (e.g., 'data-access', 'backend')"
                )
        return v

    @field_validator("deciders")
    @classmethod
    def validate_deciders(cls, v: str) -> str:
        """Ensure deciders is not empty"""
        if not v.strip():
            raise ValueError("'deciders' field cannot be empty")
        return v

    @field_validator("id")
    @classmethod
    def validate_id_format(cls, v: str) -> str:
        """Ensure ID is lowercase adr-XXX or adr-XXX-aNN format (for amendments)"""
        if not re.match(r"^adr-\d{3}(-a\d+)?$", v):
            raise ValueError(
                f"ADR id must be lowercase 'adr-XXX' format (e.g., 'adr-001') "
                f"or amendment format 'adr-XXX-aNN' (e.g., 'adr-026-a1'). Got: {v}"
            )
        return v

    @field_validator("doc_uuid")
    @classmethod
    def validate_uuid_format(cls, v: str) -> str:
        """Ensure doc_uuid is a valid UUID v4"""
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", v):
            raise ValueError(f"doc_uuid must be a valid UUID v4 format. Got: {v}")
        return v


class RFCFrontmatter(BaseModel):
    """Schema for Request for Comments frontmatter.

    REQUIRED FIELDS (all must be present):
    - title: Title without RFC prefix (e.g., "Plugin Architecture"). ID displayed by sidebar.
    - status: Current state (Draft/Proposed/Accepted/Implemented/Rejected)
    - author: Document author (person or team who wrote the RFC)
    - created: Date RFC was first created in ISO 8601 format (YYYY-MM-DD)
    - tags: List of lowercase hyphenated tags for categorization
    - id: Lowercase identifier matching filename (e.g., "rfc-015" for RFC-015-plugin-architecture.md)
    - project_id: Project identifier from docs-project.yaml (e.g., "my-project")
    - doc_uuid: Unique identifier for backend tracking (UUID v4 format)

    NOTE: The 'updated' field is no longer stored. Derive from git: git log -1 --format=%aI <file>
    """

    title: str = Field(
        ...,
        min_length=10,
        description="RFC title without prefix (e.g., 'Plugin Architecture'). The ID prefix is in the 'id' field and displayed by sidebar.",
    )
    status: Literal["Draft", "Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"] = Field(
        ...,
        description=(
            "RFC status. One of: Draft (work-in-progress), Proposed (ready for review), "
            "Accepted (approved), Rejected (declined), Implemented (completed), "
            "Deprecated (no longer recommended), Superseded (replaced by another RFC)"
        ),
    )
    author: str = Field(
        ..., description="RFC author. Use person name or team name (e.g., 'Platform Team', 'John Smith')"
    )
    created: datetime.datetime | datetime.date | str = Field(
        ...,
        description="DateTime RFC was first created in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ). Do not change after initial creation",
    )
    tags: list[str] = Field(
        default_factory=list, description="List of lowercase, hyphenated tags (e.g., ['design', 'api', 'backend'])"
    )
    id: str = Field(
        ...,
        description="Lowercase ID matching filename format: 'rfc-XXX' where XXX is 3-digit number (e.g., 'rfc-015')",
    )
    project_id: str = Field(
        ...,
        description="Project identifier from docs-project.yaml. Must match configured project ID (e.g., 'my-project')",
    )
    implements: list[str] | str | None = Field(
        default=None,
        description=(
            "Optional ids of the requirements documents this document covers (e.g. ['prd-001']). "
            "With check_traceability on, it scopes FR/AC reference resolution and claims those documents' criteria (TRC-001, TRC-004)."
        ),
    )
    doc_uuid: str = Field(
        ...,
        description="Unique identifier for backend tracking. Must be valid UUID v4 format. Generated automatically by migration script",
    )

    # Title validator removed - titles should NOT include prefix (e.g., "RFC-001:")
    # The ID prefix is in the 'id' field and displayed by the sidebar presentation layer

    @field_validator("tags")
    @classmethod
    def validate_tags_format(cls, v: list[str]) -> list[str]:
        """Ensure tags are lowercase and hyphenated"""
        for tag in v:
            if not re.match(r"^[a-z0-9\-]+$", tag):
                raise ValueError(
                    f"Invalid tag '{tag}' - tags must be lowercase with hyphens only (e.g., 'api-design', 'patterns')"
                )
        return v

    @field_validator("author")
    @classmethod
    def validate_author(cls, v: str) -> str:
        """Ensure author is not empty"""
        if not v.strip():
            raise ValueError("'author' field cannot be empty")
        return v

    @field_validator("id")
    @classmethod
    def validate_id_format(cls, v: str) -> str:
        """Ensure ID is lowercase rfc-XXX format"""
        if not re.match(r"^rfc-\d{3}$", v):
            raise ValueError(f"RFC id must be lowercase 'rfc-XXX' format (e.g., 'rfc-001'). Got: {v}")
        return v

    @field_validator("doc_uuid")
    @classmethod
    def validate_uuid_format(cls, v: str) -> str:
        """Ensure doc_uuid is a valid UUID v4"""
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", v):
            raise ValueError(f"doc_uuid must be a valid UUID v4 format. Got: {v}")
        return v


class MemoFrontmatter(BaseModel):
    """Schema for technical memo frontmatter.

    REQUIRED FIELDS (all must be present):
    - title: Title without MEMO prefix (e.g., "Load Test Results"). ID displayed by sidebar.
    - author: Document author (person or team who wrote the memo)
    - created: Date memo was first created in ISO 8601 format (YYYY-MM-DD)
    - tags: List of lowercase hyphenated tags for categorization
    - id: Lowercase identifier matching filename (e.g., "memo-010" for MEMO-010-loadtest-results.md)
    - project_id: Project identifier from docs-project.yaml (e.g., "my-project")
    - doc_uuid: Unique identifier for backend tracking (UUID v4 format)

    NOTE: The 'updated' field is no longer stored. Derive from git: git log -1 --format=%aI <file>
    """

    title: str = Field(
        ...,
        min_length=10,
        description="Memo title without prefix (e.g., 'Load Test Results'). The ID prefix is in the 'id' field and displayed by sidebar.",
    )
    author: str = Field(..., description="Memo author. Use person name or team name (e.g., 'Platform Team', 'Claude')")
    created: datetime.datetime | datetime.date | str = Field(
        ...,
        description="DateTime memo was first created in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ). Do not change after initial creation",
    )
    tags: list[str] = Field(
        default_factory=list,
        description="List of lowercase, hyphenated tags (e.g., ['implementation', 'testing', 'performance'])",
    )
    id: str = Field(
        ...,
        description="Lowercase ID matching filename format: 'memo-XXX' where XXX is 3-digit number (e.g., 'memo-010')",
    )
    project_id: str = Field(
        ...,
        description="Project identifier from docs-project.yaml. Must match configured project ID (e.g., 'my-project')",
    )
    doc_uuid: str = Field(
        ...,
        description="Unique identifier for backend tracking. Must be valid UUID v4 format. Generated automatically by migration script",
    )

    # Title validator removed - titles should NOT include prefix (e.g., "MEMO-001:")
    # The ID prefix is in the 'id' field and displayed by the sidebar presentation layer

    @field_validator("tags")
    @classmethod
    def validate_tags_format(cls, v: list[str]) -> list[str]:
        """Ensure tags are lowercase and hyphenated"""
        for tag in v:
            if not re.match(r"^[a-z0-9\-]+$", tag):
                raise ValueError(
                    f"Invalid tag '{tag}' - tags must be lowercase with hyphens only (e.g., 'architecture', 'design')"
                )
        return v

    @field_validator("author")
    @classmethod
    def validate_author(cls, v: str) -> str:
        """Ensure author is not empty"""
        if not v.strip():
            raise ValueError("'author' field cannot be empty")
        return v

    @field_validator("id")
    @classmethod
    def validate_id_format(cls, v: str) -> str:
        """Ensure ID is lowercase memo-XXX format"""
        if not re.match(r"^memo-\d{3}$", v):
            raise ValueError(f"Memo id must be lowercase 'memo-XXX' format (e.g., 'memo-001'). Got: {v}")
        return v

    @field_validator("doc_uuid")
    @classmethod
    def validate_uuid_format(cls, v: str) -> str:
        """Ensure doc_uuid is a valid UUID v4"""
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", v):
            raise ValueError(f"doc_uuid must be a valid UUID v4 format. Got: {v}")
        return v


class PRDFrontmatter(BaseModel):
    """Schema for Product Requirements Document frontmatter.

    REQUIRED FIELDS (all must be present):
    - title: Title without PRD prefix (e.g., "User Authentication System"). ID displayed by sidebar.
    - status: Current state (Draft/In Review/Approved/In Progress/Completed/Cancelled)
    - author: Document author (person or team who wrote the PRD)
    - created: Date PRD was first created in ISO 8601 format (YYYY-MM-DD)
    - target_release: Target release version or date (e.g., "v2.0.0" or "Q2 2025")
    - tags: List of lowercase hyphenated tags for categorization
    - id: Lowercase identifier matching filename (e.g., "prd-005" for prd-005-user-auth.md)
    - project_id: Project identifier from docs-project.yaml (e.g., "my-project")
    - doc_uuid: Unique identifier for backend tracking (UUID v4 format)

    NOTE: The 'updated' field is no longer stored. Derive from git: git log -1 --format=%aI <file>
    """

    title: str = Field(
        ...,
        min_length=10,
        description="PRD title without prefix (e.g., 'User Authentication System'). The ID prefix is in the 'id' field and displayed by sidebar.",
    )
    status: Literal["Draft", "In Review", "Approved", "In Progress", "Completed", "Cancelled"] = Field(
        ...,
        description="PRD status. Use 'Draft' for work-in-progress, 'Approved' for ready to implement, 'Completed' for finished",
    )
    author: str = Field(
        ..., description="PRD author. Use person name or team name (e.g., 'Product Team', 'Jane Smith')"
    )
    created: datetime.datetime | datetime.date | str = Field(
        ...,
        description="DateTime PRD was first created in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ). Do not change after initial creation",
    )
    target_release: str = Field(
        ...,
        description="Target release version or date (e.g., 'v2.0.0', 'Q2 2025', '2025-06-01')",
    )
    tags: list[str] = Field(
        default_factory=list,
        description="List of lowercase, hyphenated tags (e.g., ['feature', 'authentication', 'user-experience'])",
    )
    id: str = Field(
        ...,
        description="Lowercase ID matching filename format: 'prd-XXX' where XXX is 3-digit number (e.g., 'prd-005')",
    )
    project_id: str = Field(
        ...,
        description="Project identifier from docs-project.yaml. Must match configured project ID (e.g., 'my-project')",
    )
    implements: list[str] | str | None = Field(
        default=None,
        description=(
            "Optional ids of the requirements documents this document covers (e.g. ['prd-001']). "
            "With check_traceability on, it scopes FR/AC reference resolution and claims those documents' criteria (TRC-001, TRC-004)."
        ),
    )
    doc_uuid: str = Field(
        ...,
        description="Unique identifier for backend tracking. Must be valid UUID v4 format. Generated automatically by migration script",
    )

    # Title validator removed - titles should NOT include prefix (e.g., "PRD-001:")
    # The ID prefix is in the 'id' field and displayed by the sidebar presentation layer

    @field_validator("tags")
    @classmethod
    def validate_tags_format(cls, v: list[str]) -> list[str]:
        """Ensure tags are lowercase and hyphenated"""
        for tag in v:
            if not re.match(r"^[a-z0-9\-]+$", tag):
                raise ValueError(
                    f"Invalid tag '{tag}' - tags must be lowercase with hyphens only (e.g., 'feature', 'user-experience')"
                )
        return v

    @field_validator("author")
    @classmethod
    def validate_author(cls, v: str) -> str:
        """Ensure author is not empty"""
        if not v.strip():
            raise ValueError("'author' field cannot be empty")
        return v

    @field_validator("id")
    @classmethod
    def validate_id_format(cls, v: str) -> str:
        """Ensure ID is lowercase prd-XXX format"""
        if not re.match(r"^prd-\d{3}$", v):
            raise ValueError(f"PRD id must be lowercase 'prd-XXX' format (e.g., 'prd-001'). Got: {v}")
        return v

    @field_validator("doc_uuid")
    @classmethod
    def validate_uuid_format(cls, v: str) -> str:
        """Ensure doc_uuid is a valid UUID v4"""
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", v):
            raise ValueError(f"doc_uuid must be a valid UUID v4 format. Got: {v}")
        return v


class GenericDocFrontmatter(BaseModel):
    """Schema for generic documentation frontmatter (guides, tutorials, reference docs).

    REQUIRED FIELDS:
    - title: Document title (descriptive, no prefix required)
    - project_id: Project identifier from docs-project.yaml (e.g., "my-project")
    - doc_uuid: Unique identifier for backend tracking (UUID v4 format)

    OPTIONAL FIELDS:
    - description: Brief description of the document
    - sidebar_position: Position in Docusaurus sidebar (integer)
    - tags: List of lowercase hyphenated tags for categorization
    - id: Document identifier (if applicable, lowercase with hyphens)
    """

    title: str = Field(
        ...,
        min_length=3,
        description="Document title. Should be descriptive and clear (e.g., 'Getting Started Guide', 'API Reference')",
    )
    description: str | None = Field(
        None, description="Brief description of the document content. Optional but recommended"
    )
    sidebar_position: int | None = Field(
        None, description="Position in Docusaurus sidebar (lower numbers appear first). Optional"
    )
    tags: list[str] = Field(
        default_factory=list,
        description="List of lowercase, hyphenated tags (e.g., ['guide', 'tutorial', 'reference'])",
    )
    id: str | None = Field(
        None,
        description="Document identifier (optional). Use lowercase with hyphens if provided (e.g., 'getting-started')",
    )
    implements: list[str] | str | None = Field(
        default=None,
        description=(
            "Optional ids of the requirements documents this document covers (e.g. ['prd-001']). "
            "With check_traceability on, it scopes FR/AC reference resolution and claims those documents' criteria (TRC-001, TRC-004)."
        ),
    )
    project_id: str = Field(
        ...,
        description="Project identifier from docs-project.yaml. Must match configured project ID (e.g., 'my-project')",
    )
    doc_uuid: str = Field(
        ...,
        description="Unique identifier for backend tracking. Must be valid UUID v4 format. Generated automatically by migration script",
    )

    @field_validator("tags")
    @classmethod
    def validate_tags_format(cls, v: list[str]) -> list[str]:
        """Ensure tags are lowercase and hyphenated"""
        for tag in v:
            if not re.match(r"^[a-z0-9\-]+$", tag):
                raise ValueError(f"Invalid tag '{tag}' - tags must be lowercase with hyphens only")
        return v

    @field_validator("doc_uuid")
    @classmethod
    def validate_uuid_format(cls, v: str) -> str:
        """Ensure doc_uuid is a valid UUID v4"""
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", v):
            raise ValueError(f"doc_uuid must be a valid UUID v4 format. Got: {v}")
        return v


# Valid status values for quick reference
VALID_ADR_STATUSES = ["Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"]
VALID_RFC_STATUSES = ["Draft", "Proposed", "Accepted", "Rejected", "Implemented", "Deprecated", "Superseded"]

# Common tag suggestions (not enforced, just for reference)
COMMON_TAGS = [
    "architecture",
    "backend",
    "performance",
    "go",
    "rust",
    "testing",
    "reliability",
    "dx",
    "operations",
    "observability",
    "plugin",
    "cli",
    "protobuf",
    "api-design",
    "deployment",
    "security",
    "authentication",
    "patterns",
    "schemas",
    "registry",
]
