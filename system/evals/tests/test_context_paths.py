"""Path literals and links in skills stay inside the documented homes.

Two ratchets for the consistency pass. A `docs/<home>` literal must name a home
the placement protocol or layout guide documents, or one of the few report homes
a single skill owns. A skill or protocol must not link a workflow the workflow
index marks deprecated.
"""
from __future__ import annotations

from pathlib import Path
import re
import unittest

SUITE = Path(__file__).resolve().parents[2]
PROTOCOL = SUITE / "protocols/context-placement.md"
LAYOUT = SUITE / "skills-src/context/acs-init-context/references/canonical-doc-layout.md"
DOCS_LITERAL = re.compile(r"`docs/([A-Za-z0-9_.-]+)")
# Report homes owned by one skill each; adding one is a deliberate review decision.
SKILL_OWNED = {
    "eng-reviews": "acs-review-code-quality next-steps reports",
    "spec.md": "rule extraction's workflow norms (engineering setup guide)",
    "test-gaps.md": "acs-design-test-strategy input",
    "critical-paths.md": "acs-design-test-strategy input",
    "api-list.md": "acs-analyze-test-gaps report template",
    "data-model.md": "acs-analyze-test-gaps report template",
}


def sources() -> list[Path]:
    roots = ("skills-src", "protocols", "workflows", "docs")
    return sorted(path for root in roots for path in (SUITE / root).rglob("*.md") if not path.is_symlink())


class ContextPathTests(unittest.TestCase):
    def test_docs_literals_name_documented_homes(self):
        documented = set(DOCS_LITERAL.findall(PROTOCOL.read_text() + LAYOUT.read_text()))
        self.assertTrue({"agents", "adr", "changes", "conventions", "design", "product"} <= documented, documented)
        allowed = documented | set(SKILL_OWNED)
        unknown = {}
        for path in sources():
            for home in DOCS_LITERAL.findall(path.read_text(encoding="utf-8")):
                if home not in allowed:
                    unknown.setdefault(home, []).append(str(path.relative_to(SUITE)))
        self.assertEqual(unknown, {}, "document the home in context-placement.md or name its owning skill")

    def test_no_source_links_a_deprecated_workflow(self):
        index = (SUITE / "workflows/README.md").read_text()
        deprecated = set(re.findall(r"\]\(([a-z-]+\.md)\) — \*deprecated", index))
        self.assertTrue(deprecated)
        offenders = []
        for path in sources():
            if path.parent == SUITE / "workflows":
                continue  # The index and the deprecated files themselves.
            for target in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf-8")):
                resolved = (path.parent / target).resolve()
                if resolved.parent == (SUITE / "workflows").resolve() and resolved.name in deprecated:
                    offenders.append(f"{path.relative_to(SUITE)} -> {resolved.name}")
        self.assertEqual(offenders, [])

    def test_retired_design_document_name_is_gone(self):
        offenders = [str(path.relative_to(SUITE)) for path in sources() if "ux-design.html" in path.read_text(encoding="utf-8")]
        self.assertEqual(offenders, [], "the canonical design document is docs/design/prototype.html")


if __name__ == "__main__":
    unittest.main()
