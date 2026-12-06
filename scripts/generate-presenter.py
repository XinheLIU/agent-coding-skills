#!/usr/bin/env python3
"""Generate HTML presenter views for human review in the outer loop."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / ".scratch/presenter"


def get_metadata() -> dict[str, str]:
    """Get generation metadata."""
    import subprocess
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()[:8]
    except subprocess.CalledProcessError:
        commit = "unknown"

    timestamp = datetime.now().astimezone().replace(microsecond=0).isoformat()
    return {"commit": commit, "timestamp": timestamp}


def generate_adr_dashboard() -> str:
    """Generate ADR summary dashboard with expiry countdown."""
    adrs = []
    adr_dir = ROOT / "docs/adr"

    for adr_file in sorted(adr_dir.glob("[0-9]*.md")):
        content = adr_file.read_text()

        # Extract metadata
        title_match = re.search(r"^# (.+)$", content, re.MULTILINE)
        status_match = re.search(r"^Status: (\w+)", content, re.MULTILINE)
        date_match = re.search(r"^Last updated: (\d{4}-\d{2}-\d{2})", content, re.MULTILINE)

        # Extract expiry section
        expiry_match = re.search(
            r"## Expiry Condition\s+(.*?)(?=\n## |\Z)", content, re.DOTALL
        )

        adrs.append({
            "number": adr_file.stem.split("-")[0],
            "file": adr_file.name,
            "title": title_match.group(1) if title_match else "Unknown",
            "status": status_match.group(1) if status_match else "unknown",
            "date": date_match.group(1) if date_match else "unknown",
            "expiry": expiry_match.group(1).strip() if expiry_match else "Not documented"
        })

    metadata = get_metadata()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ADR Dashboard</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.6;
            color: #1a1a1a;
            background: #f5f5f5;
            padding: 2rem;
        }}
        .header {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
            border-left: 4px solid #2563eb;
        }}
        .header h1 {{ font-size: 1.75rem; margin-bottom: 0.5rem; }}
        .metadata {{ font-size: 0.875rem; color: #666; }}
        .authority {{ margin-top: 0.5rem; padding: 0.75rem; background: #fef3c7; border-radius: 4px; font-size: 0.875rem; }}
        .grid {{ display: grid; gap: 1.5rem; }}
        .card {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            border-left: 4px solid #e5e7eb;
        }}
        .card.accepted {{ border-left-color: #10b981; }}
        .card-header {{ display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem; }}
        .card-title {{ font-size: 1.25rem; font-weight: 600; }}
        .badge {{
            padding: 0.25rem 0.75rem;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 500;
            text-transform: uppercase;
        }}
        .badge.accepted {{ background: #d1fae5; color: #065f46; }}
        .badge.proposed {{ background: #dbeafe; color: #1e40af; }}
        .meta-row {{ display: flex; gap: 1.5rem; margin-bottom: 1rem; color: #666; font-size: 0.875rem; }}
        .expiry {{
            padding: 1rem;
            background: #f9fafb;
            border-radius: 4px;
            font-size: 0.875rem;
        }}
        .expiry-title {{ font-weight: 600; margin-bottom: 0.5rem; }}
        @media (prefers-color-scheme: dark) {{
            body {{ background: #1a1a1a; color: #e5e5e5; }}
            .header, .card {{ background: #262626; }}
            .metadata, .meta-row {{ color: #a3a3a3; }}
            .authority {{ background: #422006; color: #fef3c7; }}
            .expiry {{ background: #1c1c1c; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Architecture Decision Records Dashboard</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']} | Source: docs/adr/ @ {metadata['commit']}
        </div>
        <div class="authority">
            <strong>Authority:</strong> This is a derived view. For the authoritative record, see docs/adr/ in the repository.
        </div>
    </div>

    <div class="grid">
"""

    for adr in adrs:
        html += f"""        <div class="card {adr['status'].lower()}">
            <div class="card-header">
                <div class="card-title">ADR-{adr['number']}: {adr['title']}</div>
                <span class="badge {adr['status'].lower()}">{adr['status']}</span>
            </div>
            <div class="meta-row">
                <span>📄 {adr['file']}</span>
                <span>📅 Last updated: {adr['date']}</span>
            </div>
            <div class="expiry">
                <div class="expiry-title">Expiry Condition</div>
                <div>{adr['expiry']}</div>
            </div>
        </div>
"""

    html += """    </div>
</body>
</html>"""

    return html


def generate_validation_report() -> str:
    """Generate color-coded HTML validation report."""
    import subprocess

    metadata = get_metadata()

    # Run validation scripts and capture output
    results = []
    for script in ["system/evals/validate_suite.py", "scripts/validate-protocols.py"]:
        script_path = ROOT / script
        if script_path.exists():
            try:
                output = subprocess.check_output(
                    ["python3", str(script_path)], cwd=ROOT, text=True, stderr=subprocess.STDOUT
                )
                status = "pass"
            except subprocess.CalledProcessError as e:
                output = e.output
                status = "fail"

            results.append({
                "script": script,
                "status": status,
                "output": output
            })

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Validation Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'SF Mono', 'Monaco', 'Courier New', monospace;
            line-height: 1.6;
            color: #1a1a1a;
            background: #f5f5f5;
            padding: 2rem;
        }}
        .header {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
        }}
        .header h1 {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
        .metadata {{ font-size: 0.875rem; color: #666; margin-top: 0.5rem; }}
        .result {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            border-left: 4px solid #e5e7eb;
        }}
        .result.pass {{ border-left-color: #10b981; }}
        .result.fail {{ border-left-color: #ef4444; }}
        .result-header {{ display: flex; justify-content: space-between; margin-bottom: 1rem; }}
        .script-name {{ font-weight: 600; font-size: 1.1rem; }}
        .status {{
            padding: 0.25rem 0.75rem;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .status.pass {{ background: #d1fae5; color: #065f46; }}
        .status.fail {{ background: #fee2e2; color: #991b1b; }}
        .output {{
            background: #1a1a1a;
            color: #e5e5e5;
            padding: 1rem;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 0.875rem;
            white-space: pre-wrap;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Validation Report</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']} | Commit: {metadata['commit']}
        </div>
    </div>
"""

    for result in results:
        html += f"""    <div class="result {result['status']}">
        <div class="result-header">
            <div class="script-name">{result['script']}</div>
            <span class="status {result['status']}">{result['status']}</span>
        </div>
        <div class="output">{result['output']}</div>
    </div>
"""

    html += """</body>
</html>"""

    return html


def generate_skill_catalog() -> str:
    """Generate interactive skill catalog explorer."""
    catalog_file = ROOT / "catalog/skill-set.json"

    if not catalog_file.exists():
        return "<html><body>Catalog not found</body></html>"

    catalog = json.loads(catalog_file.read_text())
    metadata = get_metadata()

    # Group skills by phase
    phases = {}
    for skill in catalog.get("skills", []):
        skill_id = skill["id"]
        # Determine phase from skill ID pattern
        if "plan" in skill_id or "ideate" in skill_id or "explore" in skill_id:
            phase = "Plan"
        elif "design" in skill_id or "ux" in skill_id:
            phase = "Design"
        elif "build" in skill_id or "implement" in skill_id or "tdd" in skill_id:
            phase = "Build"
        elif "test" in skill_id or "review" in skill_id or "refactor" in skill_id:
            phase = "Test"
        elif "deploy" in skill_id or "ship" in skill_id or "release" in skill_id:
            phase = "Deploy"
        elif "maintain" in skill_id or "diagnose" in skill_id:
            phase = "Maintain"
        elif "context" in skill_id or "authoring" in skill_id or "research" in skill_id:
            phase = "Craft"
        else:
            phase = "Other"

        phases.setdefault(phase, []).append(skill)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skill Catalog</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.6;
            color: #1a1a1a;
            background: #f5f5f5;
            padding: 2rem;
        }}
        .header {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
        }}
        .metadata {{ font-size: 0.875rem; color: #666; margin-top: 0.5rem; }}
        .phase {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1.5rem;
        }}
        .phase-title {{ font-size: 1.5rem; font-weight: 600; margin-bottom: 1rem; }}
        .skills {{ display: grid; gap: 0.5rem; }}
        .skill {{
            padding: 0.75rem;
            background: #f9fafb;
            border-radius: 4px;
            font-family: 'SF Mono', monospace;
            font-size: 0.875rem;
        }}
        .skill-id {{ color: #2563eb; font-weight: 600; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Skill Catalog Explorer</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']} | Total skills: {len(catalog.get('skills', []))}
        </div>
    </div>
"""

    for phase, skills in sorted(phases.items()):
        html += f"""    <div class="phase">
        <div class="phase-title">{phase} ({len(skills)} skills)</div>
        <div class="skills">
"""
        for skill in sorted(skills, key=lambda s: s["id"]):
            html += f"""            <div class="skill">
                <span class="skill-id">{skill['id']}</span>
            </div>
"""
        html += """        </div>
    </div>
"""

    html += """</body>
</html>"""

    return html


def generate_change_status() -> str:
    """Generate change status board showing active efforts."""
    changes_dir = ROOT / "docs/changes"
    metadata = get_metadata()

    changes = []
    if changes_dir.exists():
        for change_dir in sorted(changes_dir.iterdir()):
            if change_dir.is_dir():
                # Look for task files
                tasks_dir = change_dir / "tasks"
                task_count = len(list(tasks_dir.glob("*.md"))) if tasks_dir.exists() else 0

                changes.append({
                    "id": change_dir.name,
                    "task_count": task_count
                })

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Change Status Board</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.6;
            color: #1a1a1a;
            background: #f5f5f5;
            padding: 2rem;
        }}
        .header {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
        }}
        .metadata {{ font-size: 0.875rem; color: #666; margin-top: 0.5rem; }}
        .board {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.5rem; }}
        .card {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            border-left: 4px solid #2563eb;
        }}
        .card-title {{ font-size: 1.25rem; font-weight: 600; margin-bottom: 0.5rem; }}
        .task-count {{ color: #666; font-size: 0.875rem; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Change Status Board</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']} | Active efforts: {len(changes)}
        </div>
    </div>
    <div class="board">
"""

    for change in changes:
        html += f"""        <div class="card">
            <div class="card-title">{change['id']}</div>
            <div class="task-count">{change['task_count']} tasks</div>
        </div>
"""

    html += """    </div>
</body>
</html>"""

    return html


def main():
    parser = argparse.ArgumentParser(description="Generate presenter views for human review")
    parser.add_argument(
        "--type",
        choices=["adr", "validation", "catalog", "changes", "context", "all"],
        default="all",
        help="Report type to generate"
    )
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    generators = {
        "adr": ("adr-dashboard.html", generate_adr_dashboard),
        "validation": ("validation-report.html", generate_validation_report),
        "catalog": ("skill-catalog.html", generate_skill_catalog),
        "changes": ("change-status.html", generate_change_status),
    }

    if args.type == "all":
        types_to_generate = generators.keys()
    else:
        types_to_generate = [args.type]

    for report_type in types_to_generate:
        filename, generator = generators[report_type]
        html = generator()
        output_path = OUTPUT_DIR / filename
        output_path.write_text(html)
        print(f"Generated: {output_path}")

    # Generate context status for --all or --type=context
    if args.type in ["all", "context"]:
        import subprocess
        result = subprocess.run(
            [ROOT / "scripts/generate-context-status.py"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"Warning: context status generation failed: {result.stderr}")


if __name__ == "__main__":
    main()
