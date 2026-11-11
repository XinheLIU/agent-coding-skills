#!/usr/bin/env python3
"""Check for stale 'needs review' markers in protocols and ADRs."""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOLS_DIR = ROOT / "system/protocols"
ADR_DIR = ROOT / "docs/adr"
THRESHOLD_DAYS = 30


def get_last_commit_date(file_path: Path) -> datetime | None:
    """Get the date of the last commit that touched this file."""
    try:
        result = subprocess.check_output(
            ["git", "log", "-1", "--format=%ct", str(file_path)],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL
        )
        if result.strip():
            timestamp = int(result.strip())
            return datetime.fromtimestamp(timestamp)
    except (subprocess.CalledProcessError, ValueError):
        pass
    return None


def check_freshness_markers(file_path: Path) -> list[str]:
    """Check for stale freshness markers."""
    content = file_path.read_text()
    errors = []

    # Look for freshness markers (current, needs review, disputed)
    markers = {
        "needs review": r"(?i)\bneeds review\b",
        "disputed": r"(?i)\bdisputed\b"
    }

    for marker_name, pattern in markers.items():
        if re.search(pattern, content):
            last_commit = get_last_commit_date(file_path)
            if last_commit:
                age_days = (datetime.now() - last_commit).days
                if age_days > THRESHOLD_DAYS:
                    errors.append(
                        f"{file_path.relative_to(ROOT)}: "
                        f"'{marker_name}' marker is {age_days} days old (threshold: {THRESHOLD_DAYS})"
                    )

    return errors


def main() -> int:
    all_errors = []

    # Check protocols
    if PROTOCOLS_DIR.exists():
        for protocol_file in sorted(PROTOCOLS_DIR.glob("*.md")):
            errors = check_freshness_markers(protocol_file)
            all_errors.extend(errors)

    # Check ADRs
    if ADR_DIR.exists():
        for adr_file in sorted(ADR_DIR.glob("[0-9]*.md")):
            errors = check_freshness_markers(adr_file)
            all_errors.extend(errors)

    if all_errors:
        print(f"Freshness check warnings (>{THRESHOLD_DAYS} days old):")
        for error in all_errors:
            print(f"  {error}")
        return 0  # Warning only, not a failure
    else:
        print("✓ No stale 'needs review' markers found")
        return 0


if __name__ == "__main__":
    sys.exit(main())
