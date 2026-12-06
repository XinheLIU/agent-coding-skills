"""Context placement: pointer resolution and drift fixtures, plus contract parity.

Fixtures are temporary trees; nothing is written inside the repository. The
kernel reads routing files and git remotes only, so these tests exercise the
same read-only path a coordinator uses.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
SUITE = ROOT / "system"
CLI = ROOT / "scripts/acs-coordination.py"
spec = importlib.util.spec_from_file_location("coordination_kernel_placement", CLI)
kernel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kernel)

PROTOCOL = SUITE / "protocols/context-placement.md"
LAYOUT = SUITE / "skills-src/context/acs-init-context/references/canonical-doc-layout.md"
CENSUS = SUITE / "skills-src/context/acs-sync-context/references/document-census.md"


def memory(row: str | None = None) -> str:
    lines = ["# Agent Memory Configuration", "", "Last updated: 2026-12-05", "", "## Memory homes", "",
             "| Setting | Value |", "| --- | --- |", "| Work root | `.scratch/` |"]
    if row:
        lines.append(f"| Workspace | {row} |")
    return "\n".join(lines) + "\n"


def index(*pointers: str) -> str:
    return "# Workspace Index\n\nLast updated: 2026-12-05\n\n## Projects\n\n" + "\n".join(pointers) + "\n"


class PlacementResolutionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def home_workspace(self):
        self.write("home/docs/agents/workspace.md", index(
            "web (storefront app): `../web`. Read its AGENTS.md before changing it.",
            "api (payments service): `../api`.",
        ))
        self.write("home/docs/agents/memory.md", memory("this root; see `docs/agents/workspace.md`"))
        self.write("web/docs/agents/memory.md", memory("home (workspace): `../home`."))
        self.write("api/docs/agents/memory.md", memory())

    def test_home_repository_reports_two_way_and_one_way_links(self):
        self.home_workspace()
        report = kernel.placement(self.root / "home")
        self.assertEqual((report["role"], report["resolution"]), ("workspace", "workspace-root"))
        states = {link["name"]: link["state"] for link in report["links"]}
        self.assertEqual(states, {"web": "two-way", "api": "one-way"})
        self.assertEqual(report["drift"], [])

    def test_project_resolves_its_workspace_through_its_row(self):
        self.home_workspace()
        self.write("web/src/app.ts", "export {}\n")
        report = kernel.placement(self.root / "web/src/app.ts")
        self.assertEqual((report["role"], report["resolution"]), ("project", "workspace-row"))
        self.assertEqual(report["project"]["root"], str(self.root / "web"))
        self.assertEqual(report["workspace"]["root"], str(self.root / "home"))

    def test_contradicted_row_and_unlisted_project_are_drift(self):
        self.home_workspace()
        self.write("other/docs/agents/workspace.md", index())
        self.write("web/docs/agents/memory.md", memory("other (another workspace): `../other`."))
        report = kernel.placement(self.root / "home")
        self.assertIn("contradicted", [link["state"] for link in report["links"]])
        self.assertTrue(any(item.startswith("CONTRADICTED: web") for item in report["drift"]))
        from_project = kernel.placement(self.root / "web")
        self.assertTrue(any(item.startswith("NOT-LISTED") for item in from_project["drift"]))

    def test_missing_project_needs_a_clone_clause_to_be_merely_unavailable(self):
        self.write("home/docs/agents/workspace.md", index(
            "docs-site (public docs): `../docs-site`. Clone from `git@github.com:acme/docs-site.git` if missing.",
            "legacy (old tool): `../legacy`.",
        ))
        report = kernel.placement(self.root / "home")
        states = {link["name"]: link["state"] for link in report["links"]}
        self.assertEqual(states, {"docs-site": "unavailable", "legacy": "missing"})
        self.assertEqual(len(report["drift"]), 1)
        self.assertIn("legacy", report["drift"][0])

    def test_area_files_hold_pointers_past_the_inline_limit(self):
        self.write("home/docs/agents/workspace.md", index("billing (invoices and tax): see `docs/agents/projects/billing.md`."))
        self.write("home/docs/agents/projects/billing.md",
                   "# Billing\n\nLast updated: 2026-12-05\n\ninvoices (invoice service): `../invoices`.\n")
        self.write("invoices/docs/agents/memory.md", memory("home (workspace): `../home`."))
        report = kernel.placement(self.root / "home")
        self.assertEqual([(link["name"], link["state"]) for link in report["links"]], [("invoices", "two-way")])
        self.assertEqual(report["errors"], [])

    def test_monorepo_boundaries_resolve_by_row_or_enclosing_index(self):
        self.write("mono/docs/agents/workspace.md", index(
            "billing (billing package): `packages/billing`.",
            "web (web package): `packages/web`.",
        ))
        self.write("mono/docs/agents/memory.md", memory("this root; see `docs/agents/workspace.md`"))
        self.write("mono/packages/billing/docs/agents/memory.md", memory("mono (repository root): `../..`."))
        self.write("mono/packages/web/docs/agents/memory.md", memory())
        self.write("mono/packages/billing/src/invoice.py", "")
        billing = kernel.placement(self.root / "mono/packages/billing/src/invoice.py")
        self.assertEqual((billing["role"], billing["resolution"]), ("project", "workspace-row"))
        self.assertEqual(billing["project"]["root"], str(self.root / "mono/packages/billing"))
        web = kernel.placement(self.root / "mono/packages/web")
        self.assertEqual((web["role"], web["resolution"]), ("project", "enclosing-index"))
        root = kernel.placement(self.root / "mono/scripts")
        self.assertEqual(root["role"], "workspace")

    def test_single_repository_is_the_degenerate_case(self):
        self.write("solo/docs/agents/memory.md", memory())
        report = kernel.placement(self.root / "solo")
        self.assertEqual((report["role"], report["resolution"], report["workspace"]), ("standalone", "none", None))
        self.assertEqual((report["drift"], report["errors"]), ([], []))

    def test_enclosing_index_that_does_not_list_the_project_is_ignored(self):
        self.write("home/docs/agents/workspace.md", index("web (app): `web`."))
        self.write("home/scratch-clone/docs/agents/memory.md", memory())
        report = kernel.placement(self.root / "home/scratch-clone")
        self.assertEqual(report["role"], "standalone")

    def test_unavailable_workspace_with_clone_clause_is_not_drift(self):
        self.write("web/docs/agents/memory.md", memory("home (workspace): `../home`. Clone from `git@github.com:acme/home.git` if missing."))
        report = kernel.placement(self.root / "web")
        self.assertEqual(report["workspace"]["state"], "unavailable")
        self.assertEqual(report["drift"], [])

    def test_remote_mismatch_is_drift_and_spellings_compare_equal(self):
        self.home_workspace()
        self.write("home/docs/agents/workspace.md", index("web (storefront app): `../web`. Clone from `git@github.com:acme/web.git` if missing."))
        subprocess.run(["git", "init", "-q", str(self.root / "web")], check=True)
        subprocess.run(["git", "-C", str(self.root / "web"), "remote", "add", "origin", "https://github.com/acme/web"], check=True)
        self.assertEqual(kernel.placement(self.root / "home")["drift"], [])
        subprocess.run(["git", "-C", str(self.root / "web"), "remote", "set-url", "origin", "https://github.com/acme/fork"], check=True)
        drift = kernel.placement(self.root / "home")["drift"]
        self.assertTrue(any(item.startswith("REMOTE-MISMATCH: web") for item in drift), drift)

    def test_cli_exits_nonzero_on_drift(self):
        self.write("home/docs/agents/workspace.md", index("legacy (old tool): `../legacy`."))
        process = subprocess.run([sys.executable, "-B", str(CLI), "placement", str(self.root / "home")],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertTrue(json.loads(process.stdout)["drift"])


class PlacementContractParityTests(unittest.TestCase):
    """The protocol, layout guide and census must name the same vocabulary."""

    def test_layer_reason_codes_exist_in_the_layout_guide(self):
        protocol = PROTOCOL.read_text()
        layers = protocol.split("## Context layers\n", 1)[1].split("\n## ", 1)[0]
        codes = set(re.findall(r"`NOT-CONTEXT: ([a-z-]+)`", layers))
        self.assertEqual(codes, {"tooling", "interface", "generated", "private"})
        layout = LAYOUT.read_text()
        for code in codes:
            self.assertIn(f"`NOT-CONTEXT: {code}`", layout)

    def test_relocate_is_a_disposition_everywhere_it_is_used(self):
        self.assertIn("| `RELOCATE` |", LAYOUT.read_text())
        self.assertIn("`RELOCATE`", CENSUS.read_text())
        self.assertIn("## Relocation", PROTOCOL.read_text())

    def test_pointer_examples_in_the_protocol_parse(self):
        protocol = PROTOCOL.read_text()
        pointers = protocol.split("## Pointers\n", 1)[1].split("\n## ", 1)[0]
        example = re.search(r"```text\n(storefront.*?)```", pointers, re.DOTALL)
        self.assertIsNotNone(example)
        lines = example[1].strip().splitlines()
        self.assertTrue(kernel.POINTER.match(lines[0]) and kernel.POINTER.match(lines[0])["remote"])
        self.assertTrue(kernel.POINTER.match(lines[1]) and not kernel.POINTER.match(lines[1])["remote"])
        self.assertTrue(kernel.AREA.match(lines[2]))

    def test_placement_is_registered_and_linked_from_the_index(self):
        registry = json.loads((SUITE / "protocols/registry.json").read_text())
        self.assertIn("context-placement", registry["protocols"])
        self.assertIn("(context-placement.md)", (SUITE / "protocols/README.md").read_text())


if __name__ == "__main__":
    unittest.main()
