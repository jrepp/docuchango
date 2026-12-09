#!/usr/bin/env python3
"""Docuchango CLI.

Docusaurus validation and repair framework for opinionated micro-CMS documentation.
"""

from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

import click
import yaml
from rich.console import Console

from docuchango import __version__
from docuchango.config_paths import resolve_config_path
from docuchango.schemas import DocsProjectConfig
from docuchango.text_io import read_text

console = Console()


def _load_docs_project_config(root: Path) -> tuple[DocsProjectConfig | None, Path | None]:
    """Load docs-project.yaml from repo root or docs-cms."""
    candidates = [
        root / "docs-project.yaml",
        root / "docs-cms" / "docs-project.yaml",
        root / "docs" / "docs-project.yaml",
    ]
    return _load_docs_project_config_from_candidates(candidates)


def _load_docs_project_config_from_candidates(candidates: list[Path]) -> tuple[DocsProjectConfig | None, Path | None]:
    """Load the first valid docs-project.yaml from candidate paths."""
    for candidate in candidates:
        if not candidate.exists():
            continue
        try:
            data = yaml.safe_load(read_text(candidate))
            return DocsProjectConfig(**data), candidate
        except Exception:
            return None, candidate
    return None, None


def _iter_docs_project_configs(root: Path) -> list[tuple[DocsProjectConfig, Path, str | None]]:
    """Load the root docs-project.yaml plus any configured subprojects.

    The third element of each tuple is the ``project.repository_url`` that
    applies to the config (LNK-011): its own when it declares one, otherwise
    the one inherited from the config that included it, up to the root. It is
    ``None`` when no config in that chain sets one, which leaves LNK-002 a
    report.
    """
    config, config_path = _load_docs_project_config(root)
    if not config or not config_path:
        return []

    root_url = config.project.repository_url
    configs = [(config, config_path, root_url)]
    seen = {config_path.resolve()}
    pending = deque([(config, config_path, root_url)])

    while pending:
        parent_config, parent_path, parent_url = pending.popleft()
        parent_base = parent_path.parent
        allow_external_paths = parent_config.security.allow_external_paths
        for subproject in parent_config.subprojects:
            sub_path = resolve_config_path(parent_base, subproject.path, parent_base, allow_external_paths)
            if not sub_path:
                continue
            if sub_path.is_dir():
                sub_path = sub_path / "docs-project.yaml"
            if sub_path in seen:
                continue
            seen.add(sub_path)

            sub_config, loaded_path = _load_docs_project_config_from_candidates([sub_path])
            if not sub_config or not loaded_path:
                continue

            sub_url = sub_config.project.repository_url or parent_url
            configs.append((sub_config, loaded_path, sub_url))
            pending.append((sub_config, loaded_path, sub_url))

    return configs


def _discover_doc_claims(root: Path) -> dict[Path, list[tuple[str | None, str, str | None]]]:
    """Discover markdown docs mapped to the configs that claim each of them.

    The value is one ``(schema, project_id, repository_url)`` triple per
    claiming config, in the order the configs were loaded, so callers can tell
    a file governed by exactly one config from one that several configs claim.
    It is an empty list when no config claims the file (legacy discovery).
    """
    configs = _iter_docs_project_configs(root)

    if configs:
        claims: dict[Path, list[tuple[str | None, str, str | None]]] = {}

        def claim(file_path: Path, schema: str | None, project_id: str, repository_url: str | None) -> None:
            entry = (schema, project_id, repository_url)
            existing = claims.setdefault(file_path, [])
            if entry not in existing:
                existing.append(entry)

        for config, config_path, repository_url in configs:
            if not config.structure:
                continue
            config_base = config_path.parent
            allow_external_paths = config.security.allow_external_paths
            project_id = config.project.id

            structure = config.structure
            roots = structure.effective_docs_roots()

            if structure.doc_types:
                folder_schemas: dict[str, str | None] = {}
                for doc_type_cfg in structure.doc_types.values():
                    for folder in doc_type_cfg.folders:
                        # A folder claimed by two types keeps the first type's
                        # schema, as it did when each type walked separately.
                        folder_schemas.setdefault(folder, doc_type_cfg.frontmatter_schema)
            else:
                folder_schemas = structure.legacy_folder_schemas()

            for root_rel in roots:
                root_path = resolve_config_path(config_base, root_rel, config_base, allow_external_paths)
                if not root_path:
                    continue
                for folder, schema_name in folder_schemas.items():
                    folder_path = resolve_config_path(
                        root_path,
                        structure.folder_under_root(root_rel, folder),
                        root_path,
                        allow_external_paths,
                    )
                    if not folder_path:
                        continue
                    if not folder_path.exists():
                        continue
                    for file_path in folder_path.rglob("*.md"):
                        claim(file_path, schema_name, project_id, repository_url)

        if claims:
            return claims

    # Legacy mode (backwards compatibility)
    doc_patterns = [
        "adr/**/*.md",
        "rfcs/**/*.md",
        "memos/**/*.md",
        "prd/**/*.md",
        "docs-cms/adr/**/*.md",
        "docs-cms/rfcs/**/*.md",
        "docs-cms/memos/**/*.md",
        "docs-cms/prd/**/*.md",
    ]
    files: dict[Path, list[tuple[str | None, str, str | None]]] = {}
    for pattern in doc_patterns:
        for file_path in root.glob(pattern):
            files.setdefault(file_path, [])
    return files


def _schemas_from_claims(claims: dict[Path, list[tuple[str | None, str, str | None]]]) -> dict[Path, str | None]:
    """Map each discovered file to the schema configured for it.

    The value is the ``schema`` of the ``structure.doc_types`` entry (or the
    folder binding of a legacy ``adr_dir``/``rfc_dir``/``memo_dir``/``prd_dir``
    layout) that owns the file, so the fixers shape frontmatter by the
    configured schema instead of guessing from the folder name. It is ``None``
    when no config claims the file, which leaves the fixers on their
    folder-name heuristic.
    """
    return {file_path: (entries[0][0] if entries else None) for file_path, entries in claims.items()}


def _project_ids_from_claims(claims: dict[Path, list[tuple[str | None, str, str | None]]]) -> dict[Path, str | None]:
    """Map each discovered file to the project ID that governs it (FM-010).

    The value is ``None`` unless exactly one project ID claims the file: a
    folder that two configs claim has no single governing ID, and the
    placeholder fix must not guess between them. Such a file is still reported
    by ``DocValidator.check_project_ids``, which resolves the deepest owning
    config instead.
    """
    governing: dict[Path, str | None] = {}
    for file_path, entries in claims.items():
        project_ids = {project_id for _, project_id, _ in entries}
        governing[file_path] = next(iter(project_ids)) if len(project_ids) == 1 else None
    return governing


def _discover_require_frontmatter(root: Path) -> dict[Path, bool]:
    """Map each discovered file to its effective ``require_frontmatter`` flag.

    Honors ``structure.doc_types.<type>.require_frontmatter`` so plain Markdown
    lanes with ``require_frontmatter: false`` do not get synthetic frontmatter
    injected by ``fix_frontmatter_metadata``. When two configured folders nest,
    the deeper folder path takes precedence.
    """
    configs = _iter_docs_project_configs(root)
    if not configs:
        return {}

    requirements: dict[Path, tuple[int, bool]] = {}
    for config, config_path, _ in configs:
        if not config.structure or not config.structure.doc_types:
            continue
        config_base = config_path.parent
        allow_external_paths = config.security.allow_external_paths
        structure = config.structure
        roots = structure.effective_docs_roots()

        folder_flags: dict[str, bool] = {}
        for doc_type_cfg in structure.doc_types.values():
            for folder in doc_type_cfg.folders:
                folder_flags.setdefault(folder, doc_type_cfg.require_frontmatter)

        for root_rel in roots:
            root_path = resolve_config_path(config_base, root_rel, config_base, allow_external_paths)
            if not root_path:
                continue
            for folder, req_fm in folder_flags.items():
                folder_path = resolve_config_path(
                    root_path,
                    structure.folder_under_root(root_rel, folder),
                    root_path,
                    allow_external_paths,
                )
                if not folder_path or not folder_path.exists():
                    continue
                depth = len(folder_path.parts)
                for file_path in folder_path.rglob("*.md"):
                    prev = requirements.get(file_path)
                    if prev is None or depth > prev[0]:
                        requirements[file_path] = (depth, req_fm)

    return {file_path: req_fm for file_path, (_, req_fm) in requirements.items()}


def _discover_heading_spacing(root: Path) -> dict[Path, bool]:
    """Map each discovered file to its effective ``formatting.heading_spacing`` flag (FMT-013)."""
    configs = _iter_docs_project_configs(root)
    if not configs:
        return {}

    root_heading_spacing = configs[0][0].formatting.heading_spacing
    requirements: dict[Path, tuple[int, bool]] = {}
    for config, config_path, _ in configs:
        if not config.structure:
            continue
        enabled = config.formatting.heading_spacing if "formatting" in config.model_fields_set else root_heading_spacing
        config_base = config_path.parent
        allow_external_paths = config.security.allow_external_paths
        structure = config.structure
        roots = structure.effective_docs_roots()

        folders = (
            [folder for cfg in structure.doc_types.values() for folder in cfg.folders]
            if structure.doc_types
            else list(structure.legacy_folder_schemas())
        )
        for root_rel in roots:
            root_path = resolve_config_path(config_base, root_rel, config_base, allow_external_paths)
            if not root_path:
                continue
            for folder in folders:
                folder_path = resolve_config_path(
                    root_path,
                    structure.folder_under_root(root_rel, folder),
                    root_path,
                    allow_external_paths,
                )
                if not folder_path or not folder_path.exists():
                    continue
                depth = len(folder_path.parts)
                for file_path in folder_path.rglob("*.md"):
                    prev = requirements.get(file_path)
                    if prev is None or depth > prev[0]:
                        requirements[file_path] = (depth, enabled)

    return {file_path: enabled for file_path, (_, enabled) in requirements.items()}


def _repository_urls_from_claims(
    claims: dict[Path, list[tuple[str | None, str, str | None]]],
) -> dict[Path, str | None]:
    """Map each discovered file to the repository URL that governs it (LNK-011).

    The value is the ``project.repository_url`` of the config that claims the
    file, or the URL that config inherited from the one that included it. It is
    ``None`` when no config in that chain declares a URL, and also when two
    configs claim the same folder with *different* URLs: there is no single
    repository the file's links can be rewritten against, and LNK-002 stays a
    report rather than picking one.
    """
    governing: dict[Path, str | None] = {}
    for file_path, entries in claims.items():
        urls = {repository_url for _, _, repository_url in entries if repository_url}
        governing[file_path] = next(iter(urls)) if len(urls) == 1 else None
    return governing


def _discover_doc_schemas(root: Path) -> dict[Path, str | None]:
    """Discover markdown docs mapped to the schema configured for each of them."""
    return _schemas_from_claims(_discover_doc_claims(root))


def _discover_doc_files(root: Path) -> list[Path]:
    """Discover markdown docs, preferring docs-project.yaml when present."""
    return sorted(_discover_doc_claims(root))


def _empty_scan_message(repo_root: Path) -> str:
    """Build the SCAN-001 message for a run that validated nothing.

    The likeliest causes are ordered by how far the run got: no config was
    found at all, a config was found but could not be parsed, or the config
    is fine and its document folders are simply empty. Naming the one that
    applies is what turns "0 documents" into something actionable.
    """
    config, config_path = _load_docs_project_config(repo_root)
    if config_path is None:
        cause = "no docs-project.yaml was found at the repository root, in docs-cms/ or in docs/"
    elif config is None:
        cause = f"the project config at {config_path} could not be loaded"
    else:
        cause = f"the document folders configured in {config_path} contain no Markdown files"
    return (
        f"SCAN-001: No documents were found under {repo_root}, so nothing was validated "
        f"({cause}). Check that --repo-root points at the repository that holds the "
        "documentation, that docs-project.yaml exists at the repository root or in "
        "docs-cms/, and that its document folders (docs-cms/adr, docs-cms/rfcs, "
        "docs-cms/memos) contain Markdown files. Run `docuchango init` to create the "
        "tree, or pass --allow-empty to accept an empty scan."
    )


def _restore_snapshot(snapshot: dict[Path, bytes | None]) -> bool:
    """Restore files to the exact bytes captured before fixes ran.

    ``snapshot`` maps each discovered document to its original bytes, or to
    ``None`` if the path did not exist yet (in which case a fixer that
    created it gets that file deleted again). Returns whether anything was
    actually restored, so callers only report "withheld" when writes really
    happened.
    """
    restored = False
    for file_path, original in snapshot.items():
        try:
            current: bytes | None = file_path.read_bytes()
        except OSError:
            current = None
        if current == original:
            continue
        restored = True
        if original is None:
            file_path.unlink(missing_ok=True)
        else:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_bytes(original)
    return restored


def _guess_doc_type_from_path(file_path: Path) -> str | None:
    """Best-effort document type inference from path segments."""
    parts = [p.lower() for p in file_path.parts]
    if "adr" in parts:
        return "adr"
    if "rfcs" in parts or "rfc" in parts:
        return "rfc"
    if "memos" in parts or "memo" in parts:
        return "memo"
    if "prd" in parts:
        return "prd"
    return None


def _filter_files_by_doc_type(files: list[Path], doc_type: str | None) -> list[Path]:
    """Filter discovered files by requested doc type."""
    if not doc_type:
        return files
    return [f for f in files if _guess_doc_type_from_path(f) == doc_type]


@click.group()
@click.version_option(version=__version__)
def main():
    """Docuchango - Docusaurus validation and repair framework."""
    pass


@main.command()
@click.option(
    "--repo-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=Path.cwd(),
    help="Repository root directory (default: current directory)",
)
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
@click.option("--skip-build", is_flag=True, help="Skip Docusaurus build validation")
@click.option("--dry-run", is_flag=True, help="Report issues without applying fixes")
@click.option(
    "--atomic/--no-atomic",
    default=True,
    help=(
        "Roll back all fixes if issues remain after fixing (default). "
        "--no-atomic keeps partial fixes on disk even when issues remain."
    ),
)
@click.option(
    "--allow-empty",
    is_flag=True,
    help="Treat a run that finds no documents as success instead of reporting SCAN-001",
)
def validate(
    repo_root: Path,
    verbose: bool,
    skip_build: bool,
    dry_run: bool,
    atomic: bool,
    allow_empty: bool,
):
    """Validate and fix documentation files.

    By default, automatically fixes issues where possible. Use --dry-run to
    only report issues without making changes.

    Fixing runs are atomic by default: if issues remain after Phase 1 fixes
    are applied, every change made during the run is rolled back and the
    tree is left exactly as it was on disk, so a failing run never leaves a
    half-fixed document behind. The report still lists what would have
    changed, labeled "withheld" rather than "applied". Withheld fixes are
    applied automatically once the listed issues are resolved. Pass
    --no-atomic to restore the old behaviour and keep partial fixes on disk
    even when issues remain. --dry-run never writes to disk, so --atomic has
    no effect together with it.

    A run that finds no documents at all is reported as SCAN-001 and exits
    nonzero, because an empty scan is usually a wrong --repo-root or a
    repository with no docs-cms rather than a clean bill of health. Pass
    --allow-empty when a repository legitimately has no documents yet.

    Validates and fixes:
    - YAML frontmatter (status values, dates, missing fields)
    - Tags (normalize, deduplicate, sort)
    - Whitespace (trim values, remove empty fields)
    - Timestamps (created/updated from git history)
    - Code blocks (languages, blank lines, closing fences)
    - MDX escapes (angle brackets in prose that MDX reads as a JSX tag)
    - Internal links, rewritten when exactly one scanned document matches
    - Links that leave the repository, rewritten to absolute repository URLs
      when project.repository_url is set
    - Internal link reachability
    - Markdown formatting issues
    - Consistent ADR/RFC numbering
    - Requirement and acceptance-criterion traceability (opt-in TRC-001..TRC-005)
    - Semantic record IDs, required sections, size limits and commit-pinned
      source links (opt-in REC-001..006, STR-001..003, LNK-012)
    """
    from docuchango.fixes.code_blocks import fix_code_blocks
    from docuchango.fixes.cross_plugin_links import fix_cross_plugin_links
    from docuchango.fixes.frontmatter import fix_frontmatter_metadata
    from docuchango.fixes.internal_links import build_index, fix_internal_links
    from docuchango.fixes.mdx_syntax import fix_mdx_syntax
    from docuchango.fixes.timestamps import update_document_timestamps

    try:
        from docuchango.validator import DocValidator
    except ImportError as e:
        console.print(f"[red]Error importing validator: {e}[/red]")
        sys.exit(2)

    console.print("[bold blue]🔍 Validating Documentation[/bold blue]\n")
    if dry_run:
        console.print("[yellow]DRY RUN - No changes will be made[/yellow]\n")

    # Discovered document paths are resolved, so the root must be too or
    # Path.relative_to raises for a root that goes through a symlink.
    repo_root = repo_root.resolve()
    # Each discovered file is paired with the schema its docs-project.yaml
    # doc_types entry binds it to, so the frontmatter fixer shapes the block by
    # the configured schema rather than by the folder name. The value is None
    # for a file no config claims, which keeps the folder-name heuristic.
    doc_claims = _discover_doc_claims(repo_root)
    doc_schemas = _schemas_from_claims(doc_claims)
    doc_require_frontmatter = _discover_require_frontmatter(repo_root)
    doc_heading_spacing = _discover_heading_spacing(repo_root)
    # FM-010: the project ID of the config that governs each file, and None
    # when no single config does, which keeps the placeholder fix from
    # guessing.
    doc_project_ids = _project_ids_from_claims(doc_claims)
    # LNK-011: the project.repository_url of the config that governs each file,
    # inherited from the including config when a sub-project declares none, and
    # None when nothing declares one - in which case LNK-002 stays a report.
    doc_repository_urls = _repository_urls_from_claims(doc_claims)
    all_files = sorted(doc_claims)

    # Track fixes applied and remaining issues
    fixes_applied: list[tuple[Path, str]] = []
    remaining_issues: list[tuple[Path, str]] = []

    # Snapshot every discovered document before Phase 1 writes anything, so an
    # atomic run can restore the tree exactly if issues remain in Phase 2.
    # `None` means the path did not exist yet (a fixer created it); restoring
    # such a path deletes it again. --dry-run never writes, so it needs none
    # of this.
    snapshot: dict[Path, bytes | None] = {}
    if not dry_run and atomic:
        for file_path in all_files:
            try:
                snapshot[file_path] = file_path.read_bytes()
            except OSError:
                snapshot[file_path] = None

    # Phase 1: Apply automatic fixes
    if all_files:
        for file_path in all_files:
            try:
                changed, messages = fix_frontmatter_metadata(
                    file_path,
                    dry_run=dry_run,
                    schema=doc_schemas.get(file_path),
                    project_id=doc_project_ids.get(file_path),
                    require_frontmatter=doc_require_frontmatter.get(file_path, True),
                    enforce_heading_spacing=doc_heading_spacing.get(file_path, False),
                )
                if changed and messages:
                    for msg in messages:
                        fixes_applied.append((file_path, f"[Frontmatter metadata] {msg}"))
            except Exception as e:
                if verbose:
                    rel_path = file_path.relative_to(repo_root)
                    console.print(f"  [red]✗[/red] {rel_path}: Error in Frontmatter metadata - {e}")

            try:
                changed, messages = update_document_timestamps(file_path, dry_run=dry_run)
                if changed and messages:
                    for msg in messages:
                        fixes_applied.append((file_path, f"[Timestamps] {msg}"))
            except Exception as e:
                if verbose:
                    rel_path = file_path.relative_to(repo_root)
                    console.print(f"  [red]✗[/red] {rel_path}: Error in Timestamps - {e}")

            if not dry_run:
                try:
                    changed, messages = fix_code_blocks(file_path)
                    if changed and messages:
                        for msg in messages:
                            fixes_applied.append((file_path, f"[Code blocks] {msg}"))
                except Exception as e:
                    if verbose:
                        rel_path = file_path.relative_to(repo_root)
                        console.print(f"  [red]✗[/red] {rel_path}: Error in Code blocks - {e}")

                # MDX-010 runs after the code-block fixer on purpose. It only
                # rewrites prose, and what counts as prose depends on the
                # fences: fix_code_blocks closes an unclosed fence and strips
                # the stray info string off a closing one (CB-001), so running
                # it first means the masking here sees the repaired document
                # rather than one where everything after a broken fence still
                # looks like code. The cost is that a line number in an
                # MDX-010 message is the line in the partly repaired file,
                # which can differ from the line MDX-001 reported for the file
                # on disk when the same run also inserted a blank line around
                # a fence; correct masking is worth more than a message that
                # agrees with a dry run of a different document.
                try:
                    changed, messages = fix_mdx_syntax(file_path)
                    if changed and messages:
                        for msg in messages:
                            fixes_applied.append((file_path, f"[MDX syntax] {msg}"))
                except Exception as e:
                    if verbose:
                        rel_path = file_path.relative_to(repo_root)
                        console.print(f"  [red]✗[/red] {rel_path}: Error in MDX syntax - {e}")

        # LNK-010 runs after the per-file pass because it needs the whole
        # scanned set: a link is only rewritten when exactly one discovered
        # document carries the target's filename, so the candidate index has
        # to be built before any document is looked at.
        link_index = build_index(all_files, repo_root)
        for file_path in all_files:
            try:
                changed, messages = fix_internal_links(file_path, link_index, repo_root, dry_run=dry_run)
                if changed and messages:
                    for msg in messages:
                        fixes_applied.append((file_path, f"[Internal links] {msg}"))
            except Exception as e:
                if verbose:
                    rel_path = file_path.relative_to(repo_root)
                    console.print(f"  [red]✗[/red] {rel_path}: Error in Internal links - {e}")

        # LNK-011 runs last of the link fixes: it turns a link that leaves the
        # repository into an absolute repository URL, which is only possible
        # when the governing config sets project.repository_url. A file with no
        # URL is skipped and its escaping links stay LNK-002 reports.
        for file_path in all_files:
            repository_url = doc_repository_urls.get(file_path)
            if not repository_url:
                continue
            try:
                changed, messages = fix_cross_plugin_links(file_path, repo_root, repository_url, dry_run=dry_run)
                if changed and messages:
                    for msg in messages:
                        fixes_applied.append((file_path, f"[Cross-plugin links] {msg}"))
            except Exception as e:
                if verbose:
                    rel_path = file_path.relative_to(repo_root)
                    console.print(f"  [red]✗[/red] {rel_path}: Error in Cross-plugin links - {e}")

    # Phase 2: Run validation to find remaining issues
    documents_scanned = 0
    try:
        # Fixing is Phase 1 above; the validator only reports.
        validator = DocValidator(repo_root=repo_root, verbose=verbose)
        validator.scan_documents()
        # The validator also picks up plain Markdown at the configured docs
        # roots, which _discover_doc_files does not walk, so "nothing was
        # validated" needs both counts (see SCAN-001 below).
        documents_scanned = len(validator.documents)
        validator.extract_links()
        validator.validate_links()
        validator.check_project_ids()
        validator.check_date_formats()
        validator.check_ids()
        validator.check_numbering_gaps()
        validator.check_traceability()
        validator.check_authoring_rules()
        validator.check_uuids()
        validator.check_code_blocks()
        validator.check_mdx_compilation()
        validator.check_mdx_compatibility()
        validator.check_cross_plugin_links()
        validator.check_document_indexes()
        validator.check_formatting()
        validator.check_readability()

        build_passed = validator.check_typescript_config()
        build_passed = validator.check_docusaurus_build(skip_build) and build_passed

        # Collect remaining errors
        for doc in validator.documents:
            if doc.errors:
                for error in doc.errors:
                    remaining_issues.append((doc.file_path, error))

        for link in validator.all_links:
            if not link.is_valid:
                remaining_issues.append(
                    (
                        link.source_doc,
                        f"LNK-001: Line {link.line_number}: Broken link '{link.target}' - {link.error_message}",
                    )
                )

        for error in validator.errors:
            remaining_issues.append((repo_root, error))

        if not build_passed and not validator.errors:
            remaining_issues.append((repo_root, "Build validation failed"))

    except Exception as e:
        console.print(f"[bold red]Error during validation: {e}[/bold red]")
        if verbose:
            import traceback

            traceback.print_exc()
        sys.exit(2)

    # SCAN-001: a run that validated nothing is not a successful run. An
    # empty scan is almost always a wrong --repo-root, a checkout without the
    # documentation tree, or a repository that never ran `docuchango init`,
    # and reporting success for it turns a CI job into a false positive.
    if not all_files and not documents_scanned and not allow_empty:
        remaining_issues.append((repo_root, _empty_scan_message(repo_root)))

    # Atomicity: if fixing still leaves issues, roll every write in this run
    # back so the tree is either fully fixed and valid, or untouched.
    withheld = False
    if not dry_run and atomic and remaining_issues and _restore_snapshot(snapshot):
        withheld = True

    # Phase 3: Display results (simplified when no issues)
    if not fixes_applied and not remaining_issues:
        # Clean output when everything is valid
        console.print(f"Scanned {len(all_files)} files\n")
        if not all_files and not documents_scanned:
            # Only reachable with --allow-empty; say so rather than claim a
            # clean validation nobody performed.
            console.print("[bold yellow]⚠️ No documents found; empty scan allowed by --allow-empty[/bold yellow]")
        else:
            console.print("[bold green]✅ All documents valid[/bold green]")
        sys.exit(0)

    # Show detailed output when there are fixes or issues
    files_with_fixes = len({f for f, _ in fixes_applied})
    files_with_issues = len({f for f, _ in remaining_issues})

    console.print(f"Scanned {len(all_files)} files\n")

    # Show fixes applied (or withheld, if the atomic rollback fired)
    if fixes_applied:
        if withheld:
            marker, style, action = "⚠", "yellow", "withheld"
        elif dry_run:
            marker, style, action = "✓", "green", "would be applied"
        else:
            marker, style, action = "✓", "green", "applied"
        console.print(f"[bold {style}]{marker} Fixes {action}: {len(fixes_applied)}[/bold {style}]")
        seen_files: set[Path] = set()
        for file_path, msg in fixes_applied:
            rel_path = file_path.relative_to(repo_root)
            if file_path not in seen_files:
                seen_files.add(file_path)
                console.print(f"  [cyan]{rel_path}[/cyan]")
            console.print(f"    • {msg}")
        console.print()

    # Show remaining issues
    if remaining_issues:
        console.print(f"[bold red]✗ Remaining issues: {len(remaining_issues)}[/bold red]")
        seen_files = set()
        for file_path, error in remaining_issues:
            try:
                rel_path = file_path.relative_to(repo_root)
            except ValueError:
                rel_path = file_path
            if file_path not in seen_files:
                seen_files.add(file_path)
                console.print(f"  [cyan]{rel_path}[/cyan]")
            console.print(f"    [red]• {error}[/red]")
        console.print()

    # Summary line
    summary_parts = []
    if files_with_fixes:
        label = "fixable" if dry_run else ("withheld" if withheld else "fixed")
        summary_parts.append(f"{files_with_fixes} {label}")
    if files_with_issues:
        summary_parts.append(f"{files_with_issues} with issues")
    if summary_parts:
        console.print(f"[dim]{', '.join(summary_parts)}[/dim]\n")

    if dry_run and fixes_applied:
        console.print("[yellow]Run without --dry-run to apply fixes[/yellow]\n")

    if withheld:
        console.print(
            f"[yellow]{len(fixes_applied)} fix(es) withheld; the tree was left untouched.[/yellow]\n"
            "[yellow]They will be applied once the issues above are resolved, "
            "or immediately with --no-atomic.[/yellow]\n"
        )

    if remaining_issues:
        console.print("[bold red]❌ Validation failed[/bold red]")
        sys.exit(1)
    else:
        console.print("[bold green]✅ All documents valid[/bold green]")
        sys.exit(0)


@main.command()
@click.option(
    "--path",
    type=click.Path(path_type=Path),
    default=None,
    help="Path where docs-cms folder should be created (default: ./docs-cms)",
)
@click.option(
    "--project-id",
    default="my-project",
    help="Project ID for docs-project.yaml (default: my-project)",
)
@click.option(
    "--project-name",
    default="My Project",
    help="Project name for docs-project.yaml (default: My Project)",
)
@click.option(
    "--force",
    is_flag=True,
    help="Overwrite existing files if they exist",
)
def init(path: Path | None, project_id: str, project_name: str, force: bool):
    """Initialize a new docs-cms folder structure with templates.

    Creates a complete docs-cms folder structure with:
    - docs-project.yaml configuration file
    - adr/, rfcs/, memos/, prd/ folders
    - Template files for each document type
    - README with usage instructions

    Examples:

        \b
        # Initialize in current directory
        docuchango init

        \b
        # Initialize with custom path
        docuchango init --path ./my-docs

        \b
        # Initialize with custom project info
        docuchango init --project-id my-app --project-name "My Application"

        \b
        # Overwrite existing files
        docuchango init --force
    """
    import datetime
    from importlib import resources

    # Set default path if not provided
    if path is None:
        path = Path.cwd() / "docs-cms"

    console.print("[bold blue]📁 Initializing docs-cms structure[/bold blue]\n")

    # Check if path exists
    if path.exists() and not force and any(path.iterdir()):  # Check if directory is not empty
        console.print(f"[yellow]⚠[/yellow]  Directory already exists: {path}")
        console.print("[yellow]Use --force to overwrite existing files[/yellow]")
        sys.exit(1)

    # Create directory structure
    console.print(f"Creating structure at: {path}\n")
    path.mkdir(parents=True, exist_ok=True)

    folders = ["adr", "rfcs", "memos", "prd", "templates"]
    for folder in folders:
        folder_path = path / folder
        folder_path.mkdir(exist_ok=True)
        console.print(f"[green]✓[/green] Created: {folder}/")

    # Copy template files
    console.print("\n[bold]Copying templates...[/bold]")

    template_files = {
        "docs-project.yaml": path / "docs-project.yaml",
        "docs-project.schema.json": path / "docs-project.schema.json",
        "README.md": path / "README.md",
        "adr-000-template.md": path / "templates" / "adr-000-template.md",
        "rfc-000-template.md": path / "templates" / "rfc-000-template.md",
        "memo-000-template.md": path / "templates" / "memo-000-template.md",
        "prd-000-template.md": path / "templates" / "prd-000-template.md",
    }

    # Get templates from package
    try:
        # Try to access package resources
        template_dir = resources.files("docuchango") / "templates"

        for template_name, dest_path in template_files.items():
            if dest_path.exists() and not force:
                console.print(f"[yellow]⊘[/yellow] Skipped: {dest_path.relative_to(path)} (already exists)")
                continue

            template_path = template_dir / template_name
            content = template_path.read_text(encoding="utf-8")

            # Customize docs-project.yaml with provided values
            # Use simultaneous replacement to prevent cascading replacement bugs
            if template_name == "docs-project.yaml":
                # Using a temporary unique marker approach to avoid collision
                markers = {
                    "my-project": "\x00PROJECT_ID\x00",
                    "My Project": "\x00PROJECT_NAME\x00",
                    "2025-01-01": "\x00DATE\x00",
                    "1.15.0": "\x00DOCUCHANGO_VERSION\x00",
                }

                # First pass: replace placeholders with unique markers
                for placeholder, marker in markers.items():
                    content = content.replace(placeholder, marker)

                # Second pass: replace markers with actual values
                content = content.replace(markers["my-project"], project_id)
                content = content.replace(markers["My Project"], project_name)
                content = content.replace(markers["2025-01-01"], datetime.date.today().isoformat())
                content = content.replace(markers["1.15.0"], __version__)

            dest_path.write_text(content)
            console.print(f"[green]✓[/green] Created: {dest_path.relative_to(path)}")

    except Exception as e:
        console.print(f"[red]✗[/red] Error copying templates: {e}")
        sys.exit(1)

    # Success message
    console.print(f"\n[bold green]✅ Successfully initialized docs-cms at {path}[/bold green]")
    console.print("\n[bold]Next steps:[/bold]")
    console.print("1. Review and customize docs-project.yaml")
    console.print("2. Use docs-project.schema.json as the config format reference")
    console.print("3. Copy a template from templates/ to create your first document")
    console.print("4. Run 'docuchango validate' to check your documents")
    console.print("\n[dim]Tip: Run 'docuchango bootstrap' for detailed setup instructions[/dim]")


@main.command()
@click.option(
    "--guide",
    type=click.Choice(["bootstrap", "agent", "best-practices", "traceability"], case_sensitive=False),
    default="bootstrap",
    help="Which guide to display (default: bootstrap)",
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    help="Save guide to file instead of displaying",
)
@click.option("--wiki", is_flag=True, help="Initialize an unnumbered wiki rooted at docs-cms.")
@click.option("--overlay", is_flag=True, help="Add a wiki subproject to an existing docs-cms layout.")
@click.option("--path", type=click.Path(path_type=Path), help="Wiki root (default: ./docs-cms).")
@click.option("--project-id", default="my-project", help="Project ID for a new wiki.")
@click.option("--project-name", default="My Project", help="Project name for a new wiki.")
@click.option(
    "--template-dir",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Replace the built-in wiki bundle with this directory.",
)
@click.option("--force", is_flag=True, help="Overwrite wiki bundle files in an existing directory.")
def bootstrap(
    guide: str,
    output: Path | None,
    wiki: bool,
    overlay: bool,
    path: Path | None,
    project_id: str,
    project_name: str,
    template_dir: Path | None,
    force: bool,
):
    """Display setup guides, or initialize a wiki with --wiki.

    Provides quick access to documentation for setting up and using docs-cms:

    - bootstrap: Step-by-step setup guide for docs-cms
    - agent: Instructions for AI agents using docs-cms
    - best-practices: Best practices for agent-CMS interaction
    - traceability: Traceable requirements, acceptance criteria, and TRC validation

    Examples:

        \b
        # Display bootstrap guide
        docuchango bootstrap

        \b
        # Display agent guide
        docuchango bootstrap --guide agent

        \b
        # Display traceability guide
        docuchango bootstrap --guide traceability

        \b
        # Save bootstrap guide to file
        docuchango bootstrap --output /path/to/BOOTSTRAP_GUIDE.md
    """
    if wiki:
        if output is not None or guide != "bootstrap":
            raise click.UsageError("--wiki cannot be combined with --output or --guide.")
        from docuchango.wiki import initialize_wiki

        target = path or Path.cwd() / "docs-cms"
        if overlay:
            if force or project_id != "my-project" or project_name != "My Project":
                raise click.UsageError(
                    "--overlay inherits project identity and cannot use --force or project overrides."
                )
            from docuchango.wiki import initialize_wiki_overlay

            initialize_wiki_overlay(target, template_dir)
            target = target / "wiki"
        else:
            initialize_wiki(target, project_id, project_name, template_dir, force)
        console.print(f"[green]Initialized wiki at {target}[/green]")
        console.print(f"Start at {target / 'README.md'}")
        console.print(f"Initialization prompt: {target / 'templates' / 'INITIALIZE.md'}")
        return
    if (
        path is not None
        or template_dir is not None
        or force
        or overlay
        or project_id != "my-project"
        or project_name != "My Project"
    ):
        raise click.UsageError("Wiki initialization options require --wiki.")

    # Map guide names to file names
    guide_files = {
        "bootstrap": "BOOTSTRAP_GUIDE.md",
        "agent": "AGENT_GUIDE.md",
        "best-practices": "BEST_PRACTICES.md",
        "traceability": "ACCEPTANCE_CRITERIA.md",
    }

    guide_file = guide_files[guide.lower()]

    # Try to find the guide in the package
    try:
        import importlib.resources as resources

        guide_path = resources.files("docuchango") / ".." / "docs" / guide_file
        guide_content = guide_path.read_text()

    except (FileNotFoundError, ModuleNotFoundError):
        # Fallback: try relative to the script location
        script_dir = Path(__file__).parent.parent
        guide_path = script_dir / "docs" / guide_file

        if not guide_path.exists():
            from rich.console import Console as RichConsole

            stderr_console = RichConsole(stderr=True)
            stderr_console.print(f"[red]✗[/red] Guide not found: {guide_file}")
            stderr_console.print(f"[dim]Searched in: {guide_path}[/dim]")
            sys.exit(1)

        guide_content = guide_path.read_text()

    # Output or display
    if output:
        output.write_text(guide_content)
        console.print(f"[green]✓[/green] Saved {guide} guide to: {output}")
    else:
        # Display with rich markdown rendering
        from rich.markdown import Markdown

        console.print(Markdown(guide_content))


# ==============================================================================
# Bulk command group
# ==============================================================================


@main.group()
def bulk():
    """Bulk operations on documentation frontmatter.

    Commands for updating frontmatter fields across multiple documents at once.
    """
    pass


@bulk.command("update")
@click.option(
    "--set",
    "set_field",
    metavar="FIELD=VALUE",
    help="Set field value (creates or updates)",
)
@click.option(
    "--add",
    "add_field",
    metavar="FIELD=VALUE",
    help="Add field only if it doesn't exist",
)
@click.option(
    "--remove",
    "remove_field",
    metavar="FIELD",
    help="Remove field from frontmatter",
)
@click.option(
    "--rename",
    "rename_field",
    metavar="OLD=NEW",
    help="Rename field (preserves value)",
)
@click.option(
    "--type",
    "doc_type",
    type=click.Choice(["adr", "rfc", "memo", "prd"]),
    help="Filter by document type",
)
@click.option(
    "--path",
    "target_path",
    type=click.Path(exists=True, path_type=Path),
    help="Target directory (default: current directory)",
)
@click.option("--dry-run", is_flag=True, help="Preview changes without applying")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def bulk_update(
    set_field: str | None,
    add_field: str | None,
    remove_field: str | None,
    rename_field: str | None,
    doc_type: str | None,
    target_path: Path | None,
    dry_run: bool,
    verbose: bool,
):
    """Bulk update frontmatter fields across documents.

    Perform bulk updates on YAML frontmatter fields. Exactly one operation
    must be specified per invocation.

    Examples:

        \b
        # Set status to 'Accepted' on all ADRs
        docuchango bulk update --set status=Accepted --type adr

        \b
        # Add project_id field only where missing
        docuchango bulk update --add project_id=my-project

        \b
        # Remove deprecated field from all docs
        docuchango bulk update --remove legacy_field

        \b
        # Rename field across all documents
        docuchango bulk update --rename old_name=new_name

        \b
        # Preview changes without applying
        docuchango bulk update --set status=Draft --dry-run
    """
    from docuchango.fixes.bulk_update import bulk_update_files

    # Validate exactly one operation
    ops = [set_field, add_field, remove_field, rename_field]
    ops_provided = [op for op in ops if op is not None]

    if len(ops_provided) == 0:
        console.print("[red]Error: Must specify one of --set, --add, --remove, or --rename[/red]")
        sys.exit(1)
    if len(ops_provided) > 1:
        console.print("[red]Error: Only one operation allowed per invocation[/red]")
        sys.exit(1)

    # Parse the operation
    if set_field:
        if "=" not in set_field:
            console.print("[red]Error: --set requires FIELD=VALUE format[/red]")
            sys.exit(1)
        field_name, value = set_field.split("=", 1)
        if not field_name:
            console.print("[red]Error: --set requires a non-empty field name[/red]")
            sys.exit(1)
        operation = "set"
    elif add_field:
        if "=" not in add_field:
            console.print("[red]Error: --add requires FIELD=VALUE format[/red]")
            sys.exit(1)
        field_name, value = add_field.split("=", 1)
        if not field_name:
            console.print("[red]Error: --add requires a non-empty field name[/red]")
            sys.exit(1)
        operation = "add"
    elif remove_field:
        field_name = remove_field
        if not field_name:
            console.print("[red]Error: --remove requires a non-empty field name[/red]")
            sys.exit(1)
        value = None
        operation = "remove"
    elif rename_field:
        if "=" not in rename_field:
            console.print("[red]Error: --rename requires OLD=NEW format[/red]")
            sys.exit(1)
        field_name, value = rename_field.split("=", 1)
        if not field_name or not value:
            console.print("[red]Error: --rename requires non-empty OLD and NEW field names[/red]")
            sys.exit(1)
        operation = "rename"

    # Find files to process
    # Discovered document paths are resolved (see docs-project.yaml driven
    # discovery in _discover_doc_files), so root must be too or
    # Path.relative_to raises for a relative or symlinked root.
    root = (target_path or Path.cwd()).resolve()

    all_files = _filter_files_by_doc_type(_discover_doc_files(root), doc_type)

    if not all_files:
        console.print("[yellow]No files found matching criteria[/yellow]")
        sys.exit(0)

    # Run bulk update
    console.print(f"[bold blue]📝 Bulk {operation}[/bold blue]")
    if dry_run:
        console.print("[yellow]DRY RUN - No changes will be made[/yellow]")
    console.print(f"Processing {len(all_files)} files...\n")

    results = bulk_update_files(all_files, field_name, value, operation, dry_run)

    # Display results
    modified_count = 0
    for file_path, changed, message in results:
        if changed or verbose:
            try:
                rel_path = file_path.relative_to(root)
            except ValueError:
                rel_path = file_path

            if changed:
                modified_count += 1
                console.print(f"[green]✓[/green] {rel_path}: {message}")
            elif verbose:
                console.print(f"[dim]⊘[/dim] {rel_path}: {message}")

    # Summary
    console.print()
    if dry_run:
        console.print(f"[yellow]Would modify {modified_count} of {len(all_files)} files[/yellow]")
        console.print("[dim]Run without --dry-run to apply changes[/dim]")
    else:
        console.print(f"[green]Modified {modified_count} of {len(all_files)} files[/green]")


@bulk.command("timestamps")
@click.option(
    "--type",
    "doc_type",
    type=click.Choice(["adr", "rfc", "memo", "prd"]),
    help="Filter by document type",
)
@click.option(
    "--path",
    "target_path",
    type=click.Path(exists=True, path_type=Path),
    help="Target directory (default: current directory)",
)
@click.option("--dry-run", is_flag=True, help="Preview changes without applying")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def bulk_timestamps(
    doc_type: str | None,
    target_path: Path | None,
    dry_run: bool,
    verbose: bool,
):
    """Derive created timestamp from git history.

    Adds missing frontmatter 'created' field based on git commit history.
    Existing 'created' values are preserved as immutable metadata.
    The added 'created' date is set to the first commit datetime.

    Also migrates legacy 'date' fields to the new 'created' format.

    Note: The 'updated' field is not stored as it can be derived from git history.

    Examples:

        \b
        # Update timestamps for all documents
        docuchango bulk timestamps

        \b
        # Update only ADR timestamps
        docuchango bulk timestamps --type adr

        \b
        # Preview changes without applying
        docuchango bulk timestamps --dry-run

        \b
        # Show all files including unchanged
        docuchango bulk timestamps --verbose
    """
    from docuchango.fixes.timestamps import update_document_timestamps

    # Find files to process
    # Discovered document paths are resolved (see docs-project.yaml driven
    # discovery in _discover_doc_files), so root must be too or
    # Path.relative_to raises for a relative or symlinked root.
    root = (target_path or Path.cwd()).resolve()

    all_files = _filter_files_by_doc_type(_discover_doc_files(root), doc_type)

    if not all_files:
        console.print("[yellow]No files found matching criteria[/yellow]")
        sys.exit(0)

    # Run timestamp updates
    console.print("[bold blue]🕐 Updating timestamps from git history[/bold blue]")
    if dry_run:
        console.print("[yellow]DRY RUN - No changes will be made[/yellow]")
    console.print(f"Processing {len(all_files)} files...\n")

    modified_count = 0
    error_count = 0

    for file_path in all_files:
        try:
            changed, messages = update_document_timestamps(file_path, dry_run=dry_run)

            try:
                rel_path = file_path.relative_to(root)
            except ValueError:
                rel_path = file_path

            if changed:
                modified_count += 1
                console.print(f"[green]✓[/green] {rel_path}")
                for msg in messages:
                    console.print(f"    {msg}")
            elif verbose:
                if messages:
                    console.print(f"[dim]⊘[/dim] {rel_path}: {messages[0]}")
                else:
                    console.print(f"[dim]⊘[/dim] {rel_path}: No changes needed")

        except Exception as e:
            error_count += 1
            try:
                rel_path = file_path.relative_to(root)
            except ValueError:
                rel_path = file_path
            console.print(f"[red]✗[/red] {rel_path}: {e}")

    # Summary
    console.print()
    if dry_run:
        console.print(f"[yellow]Would modify {modified_count} of {len(all_files)} files[/yellow]")
        if error_count:
            console.print(f"[red]Errors: {error_count}[/red]")
        console.print("[dim]Run without --dry-run to apply changes[/dim]")
    else:
        console.print(f"[green]Modified {modified_count} of {len(all_files)} files[/green]")
        if error_count:
            console.print(f"[red]Errors: {error_count}[/red]")


@bulk.command("compress-ids")
@click.option(
    "--type",
    "doc_type",
    type=click.Choice(["adr", "rfc", "memo", "prd"]),
    help="Filter by document type",
)
@click.option(
    "--path",
    "target_path",
    type=click.Path(exists=True, path_type=Path),
    help="Repository or docs root (default: current directory)",
)
@click.option("--dry-run", is_flag=True, help="Preview changes without applying")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def bulk_compress_ids(
    doc_type: str | None,
    target_path: Path | None,
    dry_run: bool,
    verbose: bool,
):
    """Compress document IDs and update references.

    Renumbers documents of each selected type into a contiguous sequence while
    preserving filename suffixes. References across the repository are rewritten,
    then an audit reports stale or missing document-like references.

    Examples:

        \b
        # Compress all document types
        docuchango bulk compress-ids

        \b
        # Compress only memos: memo-001, memo-010 -> memo-001, memo-002
        docuchango bulk compress-ids --type memo

        \b
        # Preview all renames and reference updates
        docuchango bulk compress-ids --dry-run --verbose
    """
    from docuchango.fixes.id_compression import compress_document_ids

    # Discovered document paths are resolved (see docs-project.yaml driven
    # discovery in _discover_doc_files), so root must be too or
    # Path.relative_to raises for a relative or symlinked root.
    root = (target_path or Path.cwd()).resolve()
    discovered_files = _discover_doc_files(root)
    all_files = _filter_files_by_doc_type(discovered_files, doc_type)

    if not all_files:
        console.print("[yellow]No files found matching criteria[/yellow]")
        sys.exit(0)

    console.print("[bold blue]🗜️  Compressing document IDs[/bold blue]")
    if dry_run:
        console.print("[yellow]DRY RUN - No changes will be made[/yellow]")
    console.print(f"Processing {len(all_files)} files...\n")

    try:
        result = compress_document_ids(root, discovered_files, doc_type=doc_type, dry_run=dry_run)
    except Exception as e:
        console.print(f"[red]✗[/red] {e}")
        sys.exit(1)

    action = "Would renumber" if dry_run else "Renumbered"
    if result.changes:
        console.print(f"[green]{action} {len(result.changes)} document(s)[/green]")
        for change in result.changes:
            old_rel = change.file_path.relative_to(root)
            new_rel = change.new_path.relative_to(root)
            console.print(f"  {change.old_id} → {change.new_id}: {old_rel} → {new_rel}")
    else:
        console.print("[green]Document IDs are already contiguous[/green]")

    if result.updated_files:
        action = "Would update" if dry_run else "Updated"
        console.print(f"\n[green]{action} references in {len(result.updated_files)} file(s)[/green]")
        if verbose:
            for file_path, count in sorted(result.updated_files.items()):
                rel_path = file_path.relative_to(root)
                console.print(f"  {rel_path}: {count} change(s)")
    else:
        console.print("\n[green]No references needed updates[/green]")

    if result.synced_files:
        action = "Would sync" if dry_run else "Synced"
        console.print(f"\n[green]{action} frontmatter IDs in {len(result.synced_files)} file(s)[/green]")
        if verbose:
            for file_path in result.synced_files:
                rel_path = file_path.relative_to(root)
                console.print(f"  {rel_path}")

    if result.stale_references:
        console.print(f"\n[red]Stale references after rewrite: {len(result.stale_references)}[/red]")
        for hit in result.stale_references[:25]:
            rel_path = hit.file_path.relative_to(root)
            console.print(f"  {rel_path}:{hit.line_number}: {hit.reference}")
        if len(result.stale_references) > 25:
            console.print(f"  ... and {len(result.stale_references) - 25} more")
    else:
        console.print("\n[green]No stale references to old IDs found[/green]")

    if result.missing_references:
        console.print(f"\n[yellow]Missing document references found: {len(result.missing_references)}[/yellow]")
        for hit in result.missing_references[:25]:
            rel_path = hit.file_path.relative_to(root)
            console.print(f"  {rel_path}:{hit.line_number}: {hit.reference}")
        if len(result.missing_references) > 25:
            console.print(f"  ... and {len(result.missing_references) - 25} more")
    elif verbose:
        console.print("\n[green]No missing document references found[/green]")

    if dry_run and (result.changes or result.updated_files):
        console.print("\n[dim]Run without --dry-run to apply changes[/dim]")


@main.command("migrate")
@click.option(
    "--project-id",
    required=True,
    help="Project ID to set for documents missing project_id",
)
@click.option(
    "--type",
    "doc_type",
    type=click.Choice(["adr", "rfc", "memo", "prd"]),
    help="Filter by document type",
)
@click.option(
    "--path",
    "target_path",
    type=click.Path(exists=True, path_type=Path),
    help="Target directory (default: current directory)",
)
@click.option("--dry-run", is_flag=True, help="Preview changes without applying")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def migrate(
    project_id: str,
    doc_type: str | None,
    target_path: Path | None,
    dry_run: bool,
    verbose: bool,
):
    """Migrate documents to the current frontmatter schema.

    Performs comprehensive migration of frontmatter fields:

    \b
    - Adds missing 'project_id' field
    - Generates 'doc_uuid' (UUID v4) if missing
    - Migrates legacy 'date' field to 'created'
    - Adds 'created' from git history if missing
    - Removes deprecated/derived fields ('updated', 'date')
    - Normalizes 'id' field to lowercase format
    - Normalizes tags to lowercase with hyphens

    Note: The 'updated' field is removed because it can be derived from
    git history. Use 'docuchango bulk timestamps' to compute it on demand.

    Examples:

        \b
        # Migrate all documents
        docuchango migrate --project-id my-project

        \b
        # Migrate only ADRs
        docuchango migrate --project-id my-project --type adr

        \b
        # Preview changes without applying
        docuchango migrate --project-id my-project --dry-run

    Agent instructions to generate required fields:

        \b
        # Generate created datetime (ISO 8601 UTC):
        python -c "from datetime import datetime, timezone; print(datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))"
        # Or: date -u +%Y-%m-%dT%H:%M:%SZ

        \b
        # Generate doc_uuid:
        python -c "import uuid; print(uuid.uuid4())"
        # Or: uuidgen

        \b
        # Generate author from git config:
        git config user.name
    """
    import re
    import uuid

    import frontmatter

    from docuchango.fixes.timestamps import get_git_dates
    from docuchango.fixes.yaml_utils import dumps as frontmatter_dumps

    # Find files to process
    # Discovered document paths are resolved (see docs-project.yaml driven
    # discovery in _discover_doc_files), so root must be too or
    # Path.relative_to raises for a relative or symlinked root.
    root = (target_path or Path.cwd()).resolve()

    all_files = _filter_files_by_doc_type(_discover_doc_files(root), doc_type)

    if not all_files:
        console.print("[yellow]No files found matching criteria[/yellow]")
        sys.exit(0)

    # Run migration
    console.print("[bold blue]🔄 Migrating frontmatter to current schema[/bold blue]")
    if dry_run:
        console.print("[yellow]DRY RUN - No changes will be made[/yellow]")
    console.print(f"Processing {len(all_files)} files...\n")

    modified_count = 0
    error_count = 0

    for file_path in all_files:
        # Skip templates
        if "template" in file_path.name.lower() or file_path.name.startswith("000-"):
            if verbose:
                try:
                    rel_path = file_path.relative_to(root)
                except ValueError:
                    rel_path = file_path
                console.print(f"[dim]⊘[/dim] {rel_path}: Skipped (template)")
            continue

        try:
            content = read_text(file_path)
            post = frontmatter.loads(content)

            if not post.metadata:
                if verbose:
                    try:
                        rel_path = file_path.relative_to(root)
                    except ValueError:
                        rel_path = file_path
                    console.print(f"[dim]⊘[/dim] {rel_path}: No frontmatter")
                continue

            changes = []
            modified = False

            # Determine document type from path
            path_str = str(file_path).lower()
            if "/adr/" in path_str:
                doc_type_detected = "adr"
            elif "/rfcs/" in path_str:
                doc_type_detected = "rfc"
            elif "/memos/" in path_str:
                doc_type_detected = "memo"
            elif "/prd/" in path_str:
                doc_type_detected = "prd"
            else:
                doc_type_detected = None

            # 1. Add project_id if missing
            if "project_id" not in post.metadata:
                post.metadata["project_id"] = project_id
                changes.append(f"Added project_id: {project_id}")
                modified = True

            # 2. Generate doc_uuid if missing
            if "doc_uuid" not in post.metadata:
                new_uuid = str(uuid.uuid4())
                post.metadata["doc_uuid"] = new_uuid
                changes.append(f"Generated doc_uuid: {new_uuid}")
                modified = True

            legacy_date = post.metadata.get("date")

            # 3. Add created only when missing (preserve immutability)
            if "created" not in post.metadata:
                created_datetime, _ = get_git_dates(file_path)
                if created_datetime:
                    post.metadata["created"] = created_datetime
                    changes.append(f"Added created: {created_datetime} (from git)")
                    modified = True
                elif legacy_date is not None:
                    post.metadata["created"] = legacy_date
                    changes.append("Added created from legacy 'date' field")
                    modified = True

            # 4. Remove legacy 'date' field once created is preserved or recovered
            if "date" in post.metadata:
                del post.metadata["date"]
                changes.append("Removed deprecated 'date' field")
                modified = True

            # 5. Remove 'updated' field (derived from git history)
            if "updated" in post.metadata:
                del post.metadata["updated"]
                changes.append("Removed 'updated' field (derived from git)")
                modified = True

            # 6. Normalize id field to lowercase
            if "id" in post.metadata:
                old_id = str(post.metadata["id"])
                new_id = old_id.lower()
                if new_id != old_id:
                    post.metadata["id"] = new_id
                    changes.append(f"Normalized id: {old_id} → {new_id}")
                    modified = True
            elif doc_type_detected:
                # Generate id from filename
                # e.g., ADR-001-decision.md → adr-001
                filename = file_path.stem.lower()
                match = re.match(rf"({doc_type_detected})-(\d+)", filename)
                if match:
                    new_id = f"{match.group(1)}-{match.group(2).zfill(3)}"
                    post.metadata["id"] = new_id
                    changes.append(f"Generated id: {new_id}")
                    modified = True

            # 7. Normalize tags
            if "tags" in post.metadata:
                old_tags = post.metadata["tags"]
                if isinstance(old_tags, str):
                    # Convert string to list
                    old_tags = [t.strip() for t in old_tags.split(",")]
                if isinstance(old_tags, list):
                    new_tags = []
                    for tag in old_tags:
                        # Normalize: lowercase, replace spaces with hyphens
                        normalized = tag.lower().strip().replace(" ", "-")
                        # Remove non-alphanumeric except hyphens
                        normalized = re.sub(r"[^a-z0-9\-]", "", normalized)
                        if normalized:
                            new_tags.append(normalized)
                    new_tags = sorted(set(new_tags))
                    if new_tags != old_tags:
                        post.metadata["tags"] = new_tags
                        changes.append(f"Normalized tags: {old_tags} → {new_tags}")
                        modified = True

            # Write changes
            if modified and not dry_run:
                new_content = frontmatter_dumps(post)
                file_path.write_text(new_content, encoding="utf-8")

            # Report
            try:
                rel_path = file_path.relative_to(root)
            except ValueError:
                rel_path = file_path

            if modified:
                modified_count += 1
                console.print(f"[green]✓[/green] {rel_path}")
                for change in changes:
                    console.print(f"    {change}")
            elif verbose:
                console.print(f"[dim]⊘[/dim] {rel_path}: No changes needed")

        except Exception as e:
            error_count += 1
            try:
                rel_path = file_path.relative_to(root)
            except ValueError:
                rel_path = file_path
            console.print(f"[red]✗[/red] {rel_path}: {e}")

    # Summary
    console.print()
    if dry_run:
        console.print(f"[yellow]Would modify {modified_count} of {len(all_files)} files[/yellow]")
        if error_count:
            console.print(f"[red]Errors: {error_count}[/red]")
        console.print("[dim]Run without --dry-run to apply changes[/dim]")
    else:
        console.print(f"[green]Modified {modified_count} of {len(all_files)} files[/green]")
        if error_count:
            console.print(f"[red]Errors: {error_count}[/red]")


# Export the validate command as a separate entry point
def validate_main():
    """Entry point for dcc-validate command."""
    validate()


if __name__ == "__main__":
    main()
