# Validation reference

Everything `docuchango validate` checks, grouped by area. Each area lists
what is detected, what is repaired automatically when you run without
`--dry-run`, and what is reported for a person to fix.

A fixing run is atomic by default. If any issue remains once fixing
finishes, every fix from that run is withheld and the tree is left exactly
as it was before the run started. The report still lists what would have
changed, so "repaired automatically" below means what the run would write if
nothing else were wrong, not a guarantee that this run wrote it. Pass
`--no-atomic` to keep partial fixes on disk even when other issues remain.

Checks that are planned but not yet built, and the finding ID assigned to
every check, are tracked in the
[validator roadmap](../docs-cms/rfcs/rfc-003-validator-roadmap.md).

## Scan coverage

**Detected**

- `SCAN-001`: the run found no documents at all, so nothing was validated

A scan that turns up zero documents is reported as an issue and exits 1. It
is almost always a wrong `--repo-root`, a checkout that does not contain the
documentation tree, or a repository that never ran `docuchango init` - not a
clean bill of health. The message names the likeliest cause: no
`docs-project.yaml` was found at the repository root, in `docs-cms/` or in
`docs/`; the one that was found could not be loaded; or the document folders
it configures contain no Markdown files.

Neither `--dry-run` nor `--skip-build` suppresses the check.

**Left to you**

- Point `--repo-root` at the repository that holds the documentation, create
  the tree with `docuchango init`, or pass `--allow-empty` when a repository
  legitimately has no documents yet. An allowed empty scan exits 0 and says
  `No documents found; empty scan allowed by --allow-empty` rather than
  claiming a clean validation.

## Frontmatter

**Detected**

- Missing YAML frontmatter block
- Missing required fields for the selected schema: ADR, RFC, Memo and PRD require `title`, `created`, `id`, `project_id`, `doc_uuid` and their per-type fields; generic documents require only `title`, `project_id` and `doc_uuid`.
- Wrong field types or formats
- Status values not valid for the document type
- Malformed UUIDs
- `id` that does not match the filename
- `id` that does not match the number in the title
- Duplicate `id` or `doc_uuid` across documents
- `FM-010`: `project_id` that does not match the `project.id` of the config that governs the document
- `FM-011`: a `created` or `updated` value that is not `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ`
- Binary or non-UTF-8 files in a document folder

The `id`/`doc_uuid` mismatch and duplicate checks above apply only to the
standard `adr`, `rfc`, `memo` and `prd` schemas; a `generic` document is not
checked for either.

`FM-010` compares each document's `project_id` with the `project.id` of the
config that governs its folder. In a monorepo that is the sub-project's own
config, not the root one, so a document under a sub-project is measured
against the sub-project's ID. A document whose frontmatter has no `project_id`
key at all is left to the schema check above, and a document that no config
governs is skipped.

Ownership includes permitted registered scan folders, including folders outside
the config directory. The deepest owning directory wins; at equal depth, an
explicit scan folder takes precedence over a config directory or `docs_roots`
entry. A colocated wiki page therefore uses its registering wiki's project ID
even when a service config surrounds that folder. Blocked external paths do not
contribute ownership. Avoid registering the same scan folder in multiple configs.

`FM-011` accepts exactly the two forms the bundled templates use:
`YYYY-MM-DD` and `YYYY-MM-DDTHH:MM:SSZ`. Quoting makes no difference, but a
UTC offset does: `2026-09-14T09:35:12+00:00` is reported, because only `Z` is
accepted. So is a timestamp with no zone, a date with no zero padding
(`2026-9-4`) and a well-shaped but impossible date (`2026-13-45`) - the digits
are parsed, not only matched. A field that is absent or written with no value
at all is left to the schema check above; an explicit empty string is reported
as `(empty)`.

**Fixed automatically**

- Generates a frontmatter block with sensible defaults when one is missing
- Adds a missing `tags`, `project_id` or `doc_uuid` to an existing block
- `FM-010`: replaces an empty or placeholder `project_id` (`my-project`, what
  `docuchango init` and the bundled templates ship with) with the `project.id`
  of the config that governs the document, but only when exactly one config
  governs its folder
- Maps common status variants and misspellings to the valid value for the type
- Converts dates in slash, dot and long-month formats (`2026/09/14`,
  `14.09.2026`, `September 14, 2026`) to ISO 8601
- `FM-008`: normalizes tags to a sorted, de-duplicated, lowercase-with-dashes
  list. Rewriting the frontmatter keeps the newline at the end of the file
- Trims whitespace and removes empty or null values
- `FM-007`: adds `created` from git history, but only when a frontmatter
  block already exists and is missing that field; a document with no
  frontmatter at all gets today's date when its block is generated. Also
  migrates a legacy `date` field to `created`. The field is inserted inside
  the `---` block only, after `status`, else after `id`, else first. A
  `status:` or `created:` line in the body, such as a frontmatter example in a
  code fence, is never used as the anchor, so a second run changes nothing.
  A delimiter with trailing spaces or tabs, more than three dashes, or a CRLF
  ending bounds the block just as it does for the validator; an indented
  `---` inside a value does not. `date` is removed only when `created` is
  written in the same edit, and a `date:` line outside the block is never
  touched

Generating a missing frontmatter block and mapping status variants both take
the document type from the `schema` of the `doc_types` entry that owns the
file, including entries contributed by a sub-project config. A folder bound to
`schema: generic` gets a generic block with no `status` and no per-type fields,
whatever the folder is called, and a lane bound to `schema: adr` gets
ADR-shaped frontmatter even when its folder is named something else.

Only a file that no config claims falls back to inferring the type from the
standard `adr/`, `rfcs/`, `memos/` and `prd/` folder names. For a file outside
those folders the type is unknown, so a missing block is reported instead of
generated and an invalid status is reported instead of mapped.

**Left to you**

- Type or format errors that have no safe automatic value
- Missing `title` or `id` in an existing frontmatter block
- Per-type fields such as `deciders` or `author`
- Malformed UUIDs
- `id` and filename or title mismatches
- Duplicate ids or UUIDs
- Dates in a format the fixer does not recognize. `FM-011` reports the field
  and the value as written; rewriting it is left to you, because guessing
  whether `01/02/2026` is January or February is exactly what the fixer
  refuses to do
- A `project_id` that is neither empty nor the `my-project` placeholder but
  still does not match the governing config. A different value may be
  deliberate, so `FM-010` reports it and never rewrites it; set the right
  `project_id` by hand, or change `project.id` in `docs-project.yaml`

## Code blocks

**Detected**

- Opening fence with no language
- Closing fence with text after it
- Unclosed code block
- Missing blank line before or after a fence

**Fixed automatically**

- Adds `text` to bare opening fences
- Strips text from closing fences
- Adds missing closing fences
- Inserts the missing blank lines

None of these fixes run in `--dry-run`: the fixer that applies them is
skipped entirely for a dry run, so each one is reported as a plain "Detected"
issue above instead of a previewed fix, then silently fixed on the real run.

## Links

**Detected**

- `LNK-001`: internal links to files that do not exist
- Relative paths (`./x`, `../x`) that do not resolve
- Bare relative paths (`adr/adr-012-trust.md`, `other-doc`) that do not
  resolve against the linking document's folder; a suffix-less target is
  also tried with `.md`, and a link to an existing folder (`../adr/`) is
  valid as written
- Cross-references to ADRs or RFCs that do not exist
- `LNK-002`: links that resolve outside the repository root, reported one per
  link with its line number and target. A link that points elsewhere *inside*
  the repository, such as `../../internal/notes.md` or the repository
  `README.md`, is legitimate and is not reported. `LNK-011` repairs the
  finding when `project.repository_url` is set and the target exists

Links inside a code fence or an inline code span are sample text and are
neither checked nor rewritten. Reference-style links (`[text][ref]`) and
images are not checked.

**Repaired automatically**

- `LNK-010`: a broken link is rewritten to the correct relative path when
  exactly one scanned document carries the target's filename, reported as
  `LNK-010: Line 12: Rewrote link 'adr-003.md' to '../adr/adr-003-title.md'`
- `LNK-011`: a link that leaves the repository root is rewritten to an
  absolute repository URL when `project.repository_url` is set, reported as
  `LNK-011: Line 14: Rewrote link '../../shared/glossary.md' to
  'https://github.com/org/repo/blob/main/shared/glossary.md'`

`LNK-010` is the "the file moved, or the link was written from the wrong
folder" case, and it is the only one that is not a guess: the rewritten path
is checked against the same resolution `LNK-001` uses, so a repaired link is
guaranteed to resolve. The anchor and query are kept as written. A target
carrying a link title (`path "Title"`), the angle-bracket form (`<path>`) or
percent-escapes is left alone, and so is a candidate that lives outside the
repository root, since linking to it would only trade `LNK-001` for `LNK-002`.

**Left to you**

A broken link that no scanned document matches, and one that several match,
stay reports: which document was meant is a judgement call. When there are
several, the `LNK-001` message lists them relative to the linking document,
so the choice is between named paths:

```text
LNK-001: Line 14: Broken link './setup.md' - File not found: .../adr/setup.md;
2 scanned documents are named 'setup.md': ../guides/setup.md, ../handbook/setup.md.
LNK-010 rewrites a broken link only when exactly one document matches, so pick
one and write the path out.
```

### Links that leave the repository (`LNK-011`)

A relative link that climbs out of the repository root - into a sibling
checkout, or another Docusaurus plugin - cannot be satisfied by anything in
this repository. Set `project.repository_url` to the base URL under which the
repository's file tree is served and `validate` writes the absolute URL for
you:

```yaml
project:
  id: my-app
  name: My App
  repository_url: https://github.com/my-org/my-repo/blob/main
```

The rewrite is that URL, trailing slash stripped, plus the target's path
relative to `--repo-root`, in POSIX form, with the anchor or query kept as
written. Nothing forge-specific is inserted: whatever you configure is treated
as the root of the served file tree, so `/blob/main` for GitHub's blob view,
`/-/blob/main` for GitLab, or a plain file server, are all a config change
rather than a code change. The value must be an absolute `http://` or
`https://` URL with a host, and a config that sets anything else fails to
load.

Because the target is outside `--repo-root`, its relative path starts with
`../`, and those segments are taken off the end of the configured URL the way
a browser resolves them. That is what makes the rule work when you validate
one checkout of a larger tree: with `--repo-root site` and
`repository_url: https://github.com/org/repo/blob/main/site`, a link to
`../../../shared/glossary.md` becomes
`https://github.com/org/repo/blob/main/shared/glossary.md`. If the `../`
segments run past the configured URL's own path, the URL does not describe
where the target lives and the link is left alone.

In a monorepo the URL comes from the config that governs the linking document.
A sub-project that declares none inherits the URL of the config that included
it, up to the root, so one `repository_url` at the root covers a whole
monorepo; a sub-project checked out from a different repository declares its
own. When two configs claim the same folder with different URLs, there is no
single repository to rewrite against and the link stays a report.

`LNK-011` never rewrites a link whose target does not exist on disk: a link
that escapes the repository *and* points at nothing is a typo, and an
absolute URL would only hide it behind a 404. Those stay `LNK-002` reports, as
does every escaping link in a project with no `repository_url` - with a note
on the message saying that setting one would repair it. Fix those by hand and
validate again.

## MDX compatibility

**Detected**

- A `<` that starts something MDX reads as a JSX tag but that is not a valid
  element (`MDX-001`): a bare placeholder in prose such as `<token>`,
  `<agentName>` or `<time-out>`, reported as
  `MDX-001: Line 19: Unescaped '<token>' looks like a JSX tag ...`
- MDX or JSX compilation errors

A `<` or `>` is only a tag when a letter follows immediately, so comparisons
(`<5ms`, `>90%`, `a < b`, `< threshold`) are not reported. Known HTML
elements (`<br/>`, `<sup>`, `<div class="x">`), PascalCase JSX components
(`<Outlet />`), self-closing tags and CommonMark autolinks
(`<https://example.com>`, `<team@example.com>`) are all valid and are not
reported either. Code fences, inline code spans and the frontmatter block are
excluded from the check.

**Fixed automatically**

- Escapes the angle brackets of every `MDX-001` candidate as `&lt;` and
  `&gt;` (`MDX-010: Line 19: Escaped '<token>' in prose as '&lt;token&gt;'`,
  one message per candidate), which is the repair for every MDX-001 finding
  above. `MDX-001` stays the report, which is what a `--dry-run` shows
- The fix and the check are the same scan, so nothing the check tolerates is
  rewritten: comparisons, valid HTML, PascalCase components, self-closing
  tags and autolinks are left exactly as written, and so is everything inside
  a code fence (backtick or tilde), an inline code span or the frontmatter
  block. Only the opening `<` and the closing `>` of the candidate change;
  the text between them, and any `&`, is untouched, so an already escaped
  `&lt;token&gt;` is never double-escaped and a second run is a no-op
- It runs after the code-block fixes, because what counts as prose depends on
  the fences: a fence the run is about to repair would otherwise make the
  rest of the document look like code. A line number in an `MDX-010` message
  is therefore the line in the partly repaired file, which can differ from
  the line `MDX-001` reported for the file on disk when the same run also
  inserted a blank line around a fence

**Left to you**

MDX or JSX compilation errors (`MDX-002`) are reported only; they need the
document read, not a mechanical rewrite. If you would rather keep the literal
angle brackets, wrap the text in backticks by hand before running `validate`:
inline code is never touched.

## Formatting

**Detected**

- Trailing whitespace
- More than two consecutive blank lines (`FMT-002`), reported one line at a
  time as `FMT-002: Line 17: More than 2 consecutive blank lines`. A blank
  line inside a code fence or inside the frontmatter block is content -- a
  deliberate gap in sample output, a blank line in a YAML block scalar -- and
  is not counted
- A UTF-8 byte-order mark at the start of a file (`FMT-012`), which otherwise
  hides the frontmatter from the parser and gets the document reported as
  having none
- CRLF (`\r\n`) or bare CR (`\r`) line endings (`FMT-010`), reported one line
  at a time as `FMT-010: Line 12: CRLF line ending`. Python reads text with
  universal newlines, so these are invisible to every other check; the bytes on
  disk are read separately to find them. A CRLF line is *not* also reported as
  trailing whitespace

**Fixed automatically**

- Removes trailing whitespace outside code blocks, on a real run - like code
  fence fixes (above), this is not previewed in `--dry-run`: a trailing-space
  line shows up as a plain issue there, then disappears silently on the real
  run
- Removes a UTF-8 byte-order mark (`FMT-012: Removed UTF-8 byte-order mark`)
  and rewrites the file as plain UTF-8. Documents are always read with a
  leading BOM ignored, so the frontmatter behind one is parsed and validated
  normally instead of being reported as missing
- Rewrites the file with LF line endings
  (`FMT-010: Converted CRLF line endings to LF`; the message names what it
  found, so a file with both forms reads `CR and CRLF`). A mixed file is
  converted whole rather than left half and half, and a bare `\r` is treated
  the same as `\r\n`. Only the terminators change, so the rewrite is lossless,
  and it runs first so every other fixer in the same run sees LF content
- Collapses a run of three or more blank lines back to two
  (`FMT-011: Collapsed 5 blank lines to 2 at line 15`, one message per run),
  which is the repair for every FMT-002 finding above. It skips exactly what
  the check skips: runs inside a fenced code block (backtick or tilde) and
  inside the frontmatter block are left alone. The two blank lines a legal run already
  has are never touched, so the fix is idempotent

## Filenames

**Detected**

- Names that do not match `type-NNN-slug.md` or the configured pattern,
  unless `enforce_filename_pattern: false` is set for that folder
- `ID-010`: numbers missing from a type's id sequence, when that type
  opts in with `report_numbering_gaps`

By default, only files directly inside a document folder are treated as
documents. A file in a subfolder (`prd/testing/notes.md`,
`memos/private/draft.md`) is support material: it is skipped, not validated
and not renamed. Set `structure.scan_subfolders: true` (or the per-type
`structure.doc_types.<type>.scan_subfolders` override) to scan nested files
with the same rules as top-level ones; the filename pattern and expected id
are still matched against the file name, not the subfolder path. See
[Configuring docuchango](CONFIGURATION.md#scanning-nested-subfolders). An ADR
amendment (`adr-043-amendment-01-cap.md`) is expected to carry the amendment
id `adr-043-a1`, in a subfolder or not.

A jump from `adr-004` to `adr-009` is not reported by default: a gap is
usually a number deliberately retired with a withdrawn proposal. Set
`structure.doc_types.<type>.report_numbering_gaps: true` to have the missing
numbers between the lowest and highest id of that type reported as `ID-010`:

```text
ID-010: adr numbering in docs-cms/docs-project.yaml has gaps: missing 3, 5-7
(lowest adr-001, highest adr-010); run 'docuchango bulk compress-ids' to renumber
```

The finding is reported once per type, against the repository root rather than
any one document, because no single file is at fault. Sequences are grouped per
project and per id prefix, so two sub-projects of a monorepo each keep their
own `adr` sequence. An ADR amendment id (`adr-043-a1`) is not a number of its
own and is not counted. See
[Configuring docuchango](CONFIGURATION.md#reporting-numbering-gaps).

Filename problems are always left to you, because renaming can break
links elsewhere. `docuchango bulk compress-ids` can renumber documents and
update references in one step.

## Requirement traceability

Declared `implements` targets remain the resolution boundary even when they have
no recognized definitions. Unknown targets are reported; they do not enable a
fallback to unrelated documents. Only documents with no declared targets use
project-wide resolution.

Table parsing preserves empty cells and escaped pipes (`\|`). A disposition may
include an explanation or evidence link, such as `Covered (unit/integration tests)`
or `Deferred: [decision](../adr/adr-002.md)`. Unselected choices such as
`Covered / deferred / unresolved` still produce TRC-003.

TRC-001 supports document-qualified references such as `prd-001::AC-1` when
multiple sources reuse the same local ID, or when an implementing document
defines a local ID that collides with a source ID. Qualify both endpoints of
numeric ranges. Both endpoints of a range must be bounded reference tokens. A
qualification must name a declared source when `implements` is present.
Write references as plain text; IDs in code spans are ignored.

TRC-004 counts direct or range citations from declared implementers only, including
indirect requirement coverage through a cited criterion (whether the criterion
names individual requirements or a `Requirement: FR-1 through FR-3` range). When
several documents implement the same source, their citations combine to cover it.
An unrelated document's background references or unlinked criteria cannot satisfy
TRC-004 or TRC-005. Source deferral exemptions for TRC-004 and TRC-005 require a
`Scope`, `Status`, or `Priority` cell starting with the explicit value `Deferred`,
`Descoped`, `Out of scope`, or `Not in scope` (plain or bold/italic). Optional
reasons follow a colon, dash, parenthesis, or `to` (for example `Deferred to v2`).
A descriptive phrase or negated deferral does not exempt a row.

Opt-in per document type with `check_traceability: true` (see
[configuration](CONFIGURATION.md#requirement-traceability)). Each `doc_types`
lane honours its own explicit `check_traceability` setting, and groups are
resolved per owning config using the same scan-folder ownership rules as
`FM-010` and `RD-001`. Wiki overlays and unnumbered `generic` wiki lanes
therefore stay isolated from `prd`/`rfc` traceability checks even when they share
a repository or config. Any opted-in document (including a `generic`-schema FRD
lane) may define `FR-n`, `NFR-n` and `AC-n` IDs by form: a heading, a bold list
item, or a row of a table whose first column is `ID` or `Requirement`. An RFC or
FRD names the documents it covers in frontmatter `implements: [prd-001]`; that
scopes its references and claims those documents' criteria. A body link does
neither. Nothing here judges whether a criterion is meaningful or a test passes.

**Detected**

- `TRC-001`: an ID that no document defines, or that two or more define. A reference resolves against the document itself, then the documents it `implements`, or, with none declared, every defining document in the project. An `implements` id that names no scanned document is reported the same way
- `TRC-002`: the same ID defined more than once in a document
- `TRC-003`: a row of a table with a `Disposition` column whose disposition cell is empty or still the template placeholder
- `TRC-004`: an `FR-n`, `NFR-n` or `AC-n` of an implemented document that no implementer cites. A requirement counts as cited when any criterion naming it in the same source document is cited; `AC-1 through AC-4` cites every criterion defined between the endpoints; a requirement explicitly deferred in a Scope, Status or Priority cell is exempt
- `TRC-005`: an `AC-n` with no `Requirement: FR-n` clause, or a non-deferred `FR-n` that no criterion names, in a document that already defines at least one `AC-n`

**Left to you**

All five are report-only. Decide whether the missing definition, disposition,
criterion or `implements` entry exists, then write it; the validator does not
invent one. `NFR-n` is subject to TRC-004 but not to TRC-005: a non-functional
requirement may be verified by measurement without a scenario.

## Authoring rules

Opt-in per document type. All findings are report-only.

```yaml
structure:
  doc_types:
    prd:
      schema: generic
      folders: [rfcs]
      records:                       # REC-001..006
        types: {jny: journey, req: requirement, ac: criterion}
        token_field: area            # frontmatter field with the area token
        registry: ids.yaml           # areas: {run: {token: run, prd: rfcs/run.md}}; retired: [...]
        legacy_pattern: "\\b(?:AC|R|J)[1-9]\\d*\\b"
        criterion_links: [req, jny]
        covered: [req, jny]
      layout:                        # STR-001..003
        sections: [Problem, Grounding, Acceptance Criteria, Measurements + Open Questions]
        section_level: 3
        max_words: 1500
        max_figures: 2
        exempt_pattern: "^Status: Consolidated into "
      pinned_links:                  # LNK-012
        hosts: [github.com]
```

A record is defined by a paragraph or list item that starts with `<id>:`, or by
a table row whose first cell starts with the ID. The rest of that line or row is
what the definition cites, so a trace row reads
`| ac-run-cancel-race / req-run-truthful-states | jny-run-steer-active | ... |`.
IDs in code are ignored.

| ID | Finding |
| --- | --- |
| REC-001 | ID token is not the document's area token, or no token is set |
| REC-002 | ID defined more than once in the project |
| REC-003 | Retired positional ID in the body |
| REC-004 | ID listed as retired in the registry is defined again |
| REC-005 | Criterion cites no record of a required type, or cites an undefined record |
| REC-006 | Journey or requirement that no criterion cites |
| STR-001 | Required sections missing or out of order |
| STR-002 | Over the word ceiling, counting sibling SVG text; or a figure with no sibling SVG |
| STR-003 | Over the figure limit |
| LNK-012 | Source link that does not name a 40-character commit SHA |

**Left to you**

Rename or add the record, citation or section; the validator never invents one.
Word counts follow what a reader sees: link text but not URLs, inline code, and
each figure caption once.

## Index files

When `indexes` are configured, an index file is checked for:

- Every target linked when `require_all_targets` is set
- At least one entry when `require_entries` is set and its `targets` glob
  matches at least one file - an index whose targets glob matches nothing is
  allowed to be empty even with `require_entries: true`
- No links outside the target set unless `allow_extra_links` is set
- Each target listed under the correct time-bucket or milestone heading

Index findings are reported, not fixed.

## Readability

When `textstat` is installed and `readability.enabled` is true, paragraphs at
least as long as the configured minimum are scored. Paragraphs outside the
thresholds are reported with the metric that failed. Nothing is rewritten.

Settings are resolved per document from the config that owns it, so in a
monorepo with `subprojects` a sub-project can enable, disable or tune
readability on its own. A config that does not declare a `readability` block
inherits the nearest one up the `subprojects` chain, ending at the root
config. A declared block is used whole and is never merged key by key with its
parent's.

`RD-001` uses the same scan-folder ownership rules as `FM-010`. An overlay's
explicit `readability.enabled: false` also applies to its registered colocated
pages, rather than falling back to the root or a surrounding service config.

## Docusaurus build

Unless you pass `--skip-build`, docuchango also runs the project's Docusaurus
build when one is present and reports TypeScript, MDX and build errors. These
are reported for manual resolution. Use `--skip-build` in quick local runs
and in CI jobs that do not have Node installed.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Every document valid, or every issue fixed |
| 1 | Issues remain after the fixes for this run were applied (or, in `--dry-run`, simulated); under the default atomic run, the fixes this run would have made were withheld and the tree is untouched |
| 1 | Nothing was scanned at all (`SCAN-001`), unless `--allow-empty` is passed |
| 2 | The run itself failed: the validator could not be imported or raised, or the command line was wrong (a bad `--repo-root`, an unknown option) |

Treat 2 as "docuchango could not tell you anything", not as a documentation
problem. Exit code 1 does not always mean a person has to act: in
`--dry-run`, nothing is written, so a fixable problem whose fixer only runs
outside `--dry-run` (any code fence or trailing-whitespace fix, or a status
value that maps to a valid one) still counts as a remaining issue and exits
1, even though the plain `validate` form would clear it automatically. A
value the schema itself accepts without complaint, such as an unusual but
parseable `created` string, is proposed as a normalization without causing a
failing exit code either way. `--dry-run` never writes to the working tree,
so use it in CI to fail the build on whatever would still be wrong afterwards
- not as a guarantee that every fixable issue also fails the build.

Exit code 1 from a plain `validate` run also means nothing was written, as
long as the run stayed atomic (the default). If any issue remains after
fixing, `validate` restores every file its fixers touched during that run
before it reports, so a failing run cannot leave a half-fixed document in
your working tree. Run again once the reported issues are resolved and the
withheld fixes land with them, or pass `--no-atomic` to keep the partial
fixes on disk right away.
