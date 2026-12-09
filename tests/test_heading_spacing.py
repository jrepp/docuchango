"""Tests for opt-in strict Markdown heading spacing (MD022, FMT-013)."""

from pathlib import Path

from click.testing import CliRunner

from docuchango.cli import validate
from docuchango.markdown import fix_heading_spacing, heading_spacing_issues


class TestHeadingSpacingHelpers:
    """Pure unit tests for heading_spacing_issues and fix_heading_spacing."""

    def test_adds_blank_lines_before_and_after_headings(self) -> None:
        src = "# Title\nIntro paragraph.\n## Section\nBody text.\n"
        fixed, issues = fix_heading_spacing(src)

        assert [(i.line_number, i.position) for i in issues] == [
            (1, "after"),
            (3, "before"),
            (3, "after"),
        ]
        assert fixed == "# Title\n\nIntro paragraph.\n\n## Section\n\nBody text.\n"
        assert heading_spacing_issues(fixed) == []

    def test_consecutive_headings_idempotent(self) -> None:
        src = "# Title\n## First\n### Second\nBody.\n"
        fixed, issues = fix_heading_spacing(src)

        assert fixed == "# Title\n\n## First\n\n### Second\n\nBody.\n"
        assert len(issues) == 3
        assert heading_spacing_issues(fixed) == []
        fixed_again, issues_again = fix_heading_spacing(fixed)
        assert fixed_again == fixed
        assert issues_again == []

    def test_ignores_headings_in_code_fences_and_frontmatter(self) -> None:
        src = "---\ntitle: Demo\n---\n\n# Title\n\n```bash\n# shell comment\necho hi\n```\n"
        assert heading_spacing_issues(src) == []
        fixed, issues = fix_heading_spacing(src)
        assert fixed == src
        assert issues == []

    def test_heading_immediately_after_frontmatter_gets_blank_line_before(self) -> None:
        src = "---\ntitle: Demo\n---\n# Title\nBody.\n"
        fixed, issues = fix_heading_spacing(src)

        assert [(i.line_number, i.position) for i in issues] == [
            (4, "before"),
            (4, "after"),
        ]
        assert fixed == "---\ntitle: Demo\n---\n\n# Title\n\nBody.\n"
        assert heading_spacing_issues(fixed) == []


class TestHeadingSpacingCLI:
    """End-to-end validate --dry-run and autofix tests for formatting.heading_spacing."""

    def test_disabled_by_default(self, tmp_path: Path) -> None:
        arch = tmp_path / "architecture"
        arch.mkdir()
        doc = arch / "design.md"
        original = "# Design\nIntro.\n## Details\nBody.\n"
        doc.write_text(original, encoding="utf-8")
        (tmp_path / "docs-project.yaml").write_text(
            """version: "1"
project:
  id: plain-docs
  name: Plain Docs
structure:
  doc_types:
    architecture:
      schema: generic
      folders:
        - architecture
      naming_standard: kebab-case
      require_frontmatter: false
readability:
  enabled: false
""",
            encoding="utf-8",
        )

        runner = CliRunner()
        result = runner.invoke(validate, ["--repo-root", str(tmp_path), "--dry-run", "--skip-build"])
        assert result.exit_code == 0, result.output
        assert "FMT-013" not in result.output

    def test_dry_run_reports_and_live_autofixes(self, tmp_path: Path) -> None:
        arch = tmp_path / "architecture"
        arch.mkdir()
        doc = arch / "design.md"
        original = "# Design\nIntro.\n## Details\nBody.\n"
        doc.write_text(original, encoding="utf-8")
        (tmp_path / "docs-project.yaml").write_text(
            """version: "1"
project:
  id: plain-docs
  name: Plain Docs
structure:
  doc_types:
    architecture:
      schema: generic
      folders:
        - architecture
      naming_standard: kebab-case
      require_frontmatter: false
formatting:
  heading_spacing: true
readability:
  enabled: false
""",
            encoding="utf-8",
        )

        runner = CliRunner()
        dry = runner.invoke(validate, ["--repo-root", str(tmp_path), "--dry-run", "--skip-build"])
        assert dry.exit_code != 0
        assert "FMT-013" in dry.output
        assert doc.read_text(encoding="utf-8") == original

        live = runner.invoke(validate, ["--repo-root", str(tmp_path), "--skip-build"])
        assert live.exit_code == 0, live.output
        assert doc.read_text(encoding="utf-8") == "# Design\n\nIntro.\n\n## Details\n\nBody.\n"

        after = runner.invoke(validate, ["--repo-root", str(tmp_path), "--dry-run", "--skip-build"])
        assert after.exit_code == 0, after.output
