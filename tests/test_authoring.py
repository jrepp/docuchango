"""Authoring rules: semantic record IDs, layout limits, and commit-pinned links.

REC-001..006, STR-001..003 and LNK-012 are opt-in per document type through
`records`, `layout` and `pinned_links` in docs-project.yaml.
"""

from pathlib import Path

import pytest

from docuchango import authoring
from docuchango.markdown import mask_code
from docuchango.validator import DocValidator

TYPES = ["jny", "req", "ac"]
SECTIONS = "[Problem, Journeys, Requirements, Acceptance Criteria, Measurements + Open Questions]"

GOOD = """## Topic

### Problem

Users lose work.

### Journeys

jny-run-steer: The user steers active work.

### Requirements

- req-run-truthful: States stay truthful.
- req-run-origin: Inputs keep their origin.

### Acceptance Criteria

| Criterion | Journey | Result |
| --- | --- | --- |
| ac-run-cancel-race / req-run-truthful, req-run-origin | jny-run-steer | The record keeps the actual end state. |

### Measurements and Open Questions

Measure queue wait.
"""


def _project(tmp_path: Path, extra: str = "", registry: str | None = None) -> Path:
    root = tmp_path / "docs-cms"
    (root / "prd").mkdir(parents=True)
    if registry is not None:
        (root / "ids.yaml").write_text(registry, encoding="utf-8")
    reg = "        registry: ids.yaml\n" if registry is not None else ""
    (root / "docs-project.yaml").write_text(
        'version: "1"\nproject:\n  id: p\n  name: p\n'
        "structure:\n  document_folders: [prd]\n  doc_types:\n"
        "    prd:\n      schema: generic\n      folders: [prd]\n      naming_standard: kebab-case\n"
        "      require_frontmatter: false\n"
        "      records:\n        types: {jny: journey, req: requirement, ac: criterion}\n"
        f"{reg}"
        '        legacy_pattern: "\\\\b(?:AC|R|J)[1-9]\\\\d*\\\\b"\n'
        "        criterion_links: [req, jny]\n        covered: [req, jny]\n"
        f"      layout:\n        sections: {SECTIONS}\n        max_words: 200\n        max_figures: 1\n"
        '        exempt_pattern: "^Status: Moved to "\n'
        "      pinned_links: {hosts: [github.com]}\n"
        f"{extra}"
        "readability:\n  enabled: false\n",
        encoding="utf-8",
    )
    return root


def _write(root: Path, name: str, body: str, area: str | None = "run") -> None:
    front = f"---\ntitle: T\narea: {area}\n---\n\n" if area else ""
    (root / "prd" / name).write_text(front + body, encoding="utf-8")


def _findings(root: Path) -> list[str]:
    validator = DocValidator(repo_root=root.parent, verbose=False)
    validator.scan_documents()
    validator.check_authoring_rules()
    return [e for doc in validator.documents for e in doc.errors if e[:4] in {"REC-", "STR-", "LNK-"}]


def _codes(root: Path) -> list[str]:
    return sorted(e.split(":")[0] for e in _findings(root))


class TestParse:
    def test_paragraph_list_and_trace_row_definitions(self):
        trace = authoring.parse_records(mask_code(GOOD), TYPES)
        assert sorted(trace.records) == ["ac-run-cancel-race", "jny-run-steer", "req-run-origin", "req-run-truthful"]
        assert trace.records["ac-run-cancel-race"][0].cites == ["req-run-truthful", "req-run-origin", "jny-run-steer"]

    def test_ids_in_code_and_prose_are_not_definitions(self):
        text = "See ac-run-cancel-race for details.\n\n`req-run-x: code`\n"
        assert authoring.parse_records(mask_code(text), TYPES).records == {}

    def test_section_alternatives(self):
        required = ["Problem", "Measurements + Open Questions"]
        assert authoring.section_problem(["Problem", "Measurements and Open Questions"], required) == ""
        assert authoring.section_problem(["Problem", "Measurements", "Open Questions"], required) == ""
        assert authoring.section_problem(["Measurements", "Problem"], required)

    def test_visible_words_drop_urls_and_keep_link_text(self):
        text = authoring.visible_text(["See [the code](https://example.com/a/b/c) now."])
        assert authoring.word_count(text) == 4

    @pytest.mark.parametrize(
        ("target", "bad"),
        [
            ("https://github.com/o/r/blob/main/x.go", True),
            ("https://github.com/o/r/tree/v1.0", True),
            ("https://github.com/o/r/blob/" + "a" * 40 + "/x.go", False),
            ("https://github.com/o/r", False),
            ("https://example.com/o/r/blob/main/x", False),
        ],
    )
    def test_lnk012_pin_problem(self, target, bad):
        assert bool(authoring.pin_problem(target, ["github.com"])) is bad


class TestCheck:
    def test_clean_document_passes(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD)
        assert _findings(root) == []

    def test_rec001_wrong_token(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace("jny-run-steer", "jny-mem-steer"))
        assert "REC-001" in _codes(root)

    def test_rec001_token_from_registry_without_frontmatter(self, tmp_path):
        root = _project(tmp_path, registry="areas:\n  run: {token: run, prd: prd/run-state.md}\n")
        _write(root, "run-state.md", GOOD, area=None)
        assert _findings(root) == []
        _write(root, "run-state.md", GOOD.replace("req-run-origin", "req-mem-origin"), area=None)
        assert "REC-001" in _codes(root)

    def test_rec001_missing_token(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD, area=None)
        assert "REC-001" in _codes(root)

    def test_rec002_defined_in_two_documents(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD)
        _write(root, "run-copy.md", GOOD)
        assert _codes(root).count("REC-002") >= 2

    def test_rec003_positional_id(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace("Measure queue wait.", "Measure AC1 queue wait."))
        assert _codes(root) == ["REC-003"]

    def test_rec004_retired_id(self, tmp_path):
        root = _project(
            tmp_path,
            registry="areas:\n  run: {token: run, prd: prd/run-state.md}\nretired: [ac-run-cancel-race]\n",
        )
        _write(root, "run-state.md", GOOD)
        assert _codes(root) == ["REC-004"]

    def test_rec005_missing_link_and_undefined_citation(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace("| jny-run-steer | The record", "| none | The record"))
        assert "REC-005" in _codes(root)
        _write(root, "run-state.md", GOOD.replace("req-run-truthful, req-run-origin", "req-run-truthful, req-run-gone"))
        assert "REC-005" in _codes(root)

    def test_rec006_uncovered_requirement(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace(", req-run-origin |", " |"))
        assert _codes(root) == ["REC-006"]

    def test_str001_section_order(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace("### Problem", "### Background"))
        assert _codes(root) == ["STR-001"]

    def test_str002_word_limit_counts_sibling_svg(self, tmp_path):
        root = _project(tmp_path)
        (root / "prd" / "fig.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><text>' + "word " * 190 + "</text></svg>", encoding="utf-8"
        )
        _write(root, "run-state.md", GOOD.replace("Users lose work.", "Users lose work.\n\n![Figure](fig@2x.png)"))
        assert _codes(root) == ["STR-002"]

    def test_str002_missing_sibling_svg(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD.replace("Users lose work.", "Users lose work.\n\n![Figure](nope.png)"))
        assert _codes(root) == ["STR-002"]

    def test_str003_figure_limit(self, tmp_path):
        root = _project(tmp_path)
        for name in ("a", "b"):
            (root / "prd" / f"{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        _write(root, "run-state.md", GOOD.replace("Users lose work.", "![A](a.png)\n\n![B](b.png)"))
        assert _codes(root) == ["STR-003"]

    def test_layout_exempt_pattern(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "old-name.md", "## Old\n\nStatus: Moved to [new](run-state.md).\n", area=None)
        _write(root, "run-state.md", GOOD)
        assert _findings(root) == []

    def test_lnk012_unpinned_source_link(self, tmp_path):
        root = _project(tmp_path)
        _write(root, "run-state.md", GOOD + "\n[code](https://github.com/o/r/blob/main/x.go)\n")
        assert _codes(root) == ["LNK-012"]

    def test_types_not_opted_in_are_ignored(self, tmp_path):
        root = tmp_path / "docs-cms"
        (root / "prd").mkdir(parents=True)
        (root / "docs-project.yaml").write_text(
            'version: "1"\nproject:\n  id: p\n  name: p\nstructure:\n  document_folders: [prd]\n'
            "readability:\n  enabled: false\n",
            encoding="utf-8",
        )
        assert _findings(root) == []


def test_doc_type_folder_at_docs_root_is_scanned_once(tmp_path):
    root = tmp_path / "docs-cms"
    (root / "prd").mkdir(parents=True)
    (root / "docs-project.yaml").write_text(
        'version: "1"\nproject:\n  id: p\n  name: p\nstructure:\n  docs_roots: [prd]\n'
        "  document_folders: [.]\n  doc_types:\n    prd:\n      schema: generic\n      folders: [.]\n"
        "      naming_standard: kebab-case\n      require_frontmatter: false\n"
        "      records:\n        types: {jny: journey, req: requirement, ac: criterion}\n"
        "readability:\n  enabled: false\n",
        encoding="utf-8",
    )
    _write(root, "run-state.md", GOOD)
    validator = DocValidator(repo_root=root.parent, verbose=False)
    validator.scan_documents()
    assert len(validator.documents) == 1
    validator.check_authoring_rules()
    assert [e for d in validator.documents for e in d.errors if e.startswith("REC-")] == []
