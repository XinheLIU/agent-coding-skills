#!/usr/bin/env python3
"""Validate handoff envelope completeness in change records."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGES_DIR = ROOT / "docs/changes"


def check_handoff_section(file_path: Path) -> list[str]:
    """Check if handoff section has required fields."""
    content = file_path.read_text()
    errors = []

    # Look for handoff sections (case-insensitive)
    handoff_pattern = r"(?i)##\s+handoff"
    if not re.search(handoff_pattern, content):
        return []  # No handoff section, not an error

    # Extract the handoff section
    sections = re.split(r"(?m)^##\s+", content)
    handoff_section = None
    for i, section in enumerate(sections):
        if re.match(r"(?i)handoff", section):
            handoff_section = section
            break

    if not handoff_section:
        return []

    # Check for required subsections
    required = {
        "rulings": r"(?i)(rulings made|decisions|rulings):",
        "questions": r"(?i)(unresolved questions|questions|open questions):",
        "next": r"(?i)(next action|next steps|next):"
    }

    for field, pattern in required.items():
        if not re.search(pattern, handoff_section):
            errors.append(f"{file_path}: Missing '{field}' in handoff section")

    return errors


def main() -> int:
    if not CHANGES_DIR.exists():
        print("No changes directory found")
        return 0

    all_errors = []

    for change_dir in sorted(CHANGES_DIR.iterdir()):
        if not change_dir.is_dir():
            continue

        # Check all markdown files in the change directory
        for md_file in change_dir.rglob("*.md"):
            errors = check_handoff_section(md_file)
            all_errors.extend(errors)

    if all_errors:
        print("Handoff validation errors:")
        for error in all_errors:
            print(f"  {error}")
        return 1
    else:
        print("✓ All handoff sections complete")
        return 0


if __name__ == "__main__":
    sys.exit(main())
