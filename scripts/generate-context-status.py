#!/usr/bin/env python3
"""Generate Context status dashboard for human review."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / ".scratch/presenter"
MEMORY_CONFIG = ROOT / "docs/agents/memory.md"


def get_metadata() -> dict[str, str]:
    """Get generation metadata."""
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()[:8]
    except subprocess.CalledProcessError:
        commit = "unknown"

    timestamp = datetime.now().astimezone().replace(microsecond=0).isoformat()
    return {"commit": commit, "timestamp": timestamp}


def read_memory_config() -> dict:
    """Read current context configuration from memory.md."""
    if not MEMORY_CONFIG.exists():
        return {}

    content = MEMORY_CONFIG.read_text()
    config = {}

    # Extract key configuration values
    for line in content.split('\n'):
        if line.startswith('Work root:'):
            config['work_root'] = line.split(':', 1)[1].strip()
        elif line.startswith('Tracker:'):
            config['tracker'] = line.split(':', 1)[1].strip()
        elif line.startswith('Retention window:'):
            config['retention_window'] = line.split(':', 1)[1].strip()

    return config


def scan_active_runs(work_root: str) -> list[dict]:
    """Scan for active runs under work root."""
    runs = []
    work_path = ROOT / work_root.lstrip('./')

    if not work_path.exists():
        return runs

    for run_dir in work_path.iterdir():
        if not run_dir.is_dir():
            continue

        state_file = run_dir / "state.md"
        if state_file.exists():
            content = state_file.read_text()

            # Extract basic info
            change_match = re.search(r'^Change:\s*(.+)$', content, re.MULTILINE)
            status_match = re.search(r'^Canonical status:\s*(.+)$', content, re.MULTILINE)
            next_match = re.search(r'^## Next action\s+(.+?)(?=\n##|\Z)', content, re.DOTALL)

            # Get last modified time
            import os
            mtime = datetime.fromtimestamp(os.path.getmtime(state_file))
            days_old = (datetime.now() - mtime).days

            runs.append({
                'run_id': run_dir.name,
                'change': change_match.group(1) if change_match else 'Unknown',
                'status': status_match.group(1) if status_match else 'Unknown',
                'next_action': next_match.group(1).strip() if next_match else 'Not specified',
                'last_updated': mtime.strftime('%Y-%m-%d'),
                'days_old': days_old,
                'over_retention': days_old > 14  # default retention window
            })

    return runs


def find_recent_syncs() -> list[dict]:
    """Find recent context-sync HTML files."""
    syncs = []
    scratch_path = ROOT / ".scratch"

    if not scratch_path.exists():
        return syncs

    for html_file in scratch_path.rglob("context-sync-*.html"):
        date_match = re.search(r'context-sync-(\d{4}-\d{2}-\d{2})\.html', html_file.name)
        if date_match:
            syncs.append({
                'file': html_file.relative_to(ROOT),
                'date': date_match.group(1)
            })

    return sorted(syncs, key=lambda x: x['date'], reverse=True)[:3]


def generate_context_status() -> str:
    """Generate context status dashboard HTML."""
    metadata = get_metadata()
    config = read_memory_config()

    # Check if configuration exists
    config_status = "complete" if MEMORY_CONFIG.exists() else "not configured"

    # Get active runs
    work_root = config.get('work_root', '.scratch')
    runs = scan_active_runs(work_root)
    over_retention = [r for r in runs if r['over_retention']]

    # Get recent syncs
    recent_syncs = find_recent_syncs()

    # Build configuration card
    if config:
        config_rows = ""
        for key, value in config.items():
            config_rows += f"""
                <tr>
                    <td><strong>{key.replace('_', ' ').title()}</strong></td>
                    <td><code>{value}</code></td>
                </tr>
"""
    else:
        config_rows = '<tr><td colspan="2" style="text-align:center;color:var(--muted);">No configuration found</td></tr>'

    # Build active runs card
    if runs:
        runs_rows = ""
        for run in runs:
            warning_badge = ' <span class="badge warning">Over retention</span>' if run['over_retention'] else ''
            runs_rows += f"""
                <tr>
                    <td><code>{run['run_id']}</code>{warning_badge}</td>
                    <td>{run['change']}</td>
                    <td>{run['status']}</td>
                    <td class="basis">{run['last_updated']} ({run['days_old']}d old)</td>
                </tr>
"""
    else:
        runs_rows = '<tr><td colspan="4" style="text-align:center;color:var(--muted);">No active runs</td></tr>'

    # Build recent syncs card
    if recent_syncs:
        syncs_rows = ""
        for sync in recent_syncs:
            syncs_rows += f"""
                <tr>
                    <td>{sync['date']}</td>
                    <td><a href="../../{sync['file']}">{sync['file'].name}</a></td>
                </tr>
"""
    else:
        syncs_rows = '<tr><td colspan="2" style="text-align:center;color:var(--muted);">No recent syncs</td></tr>'

    # Build warnings
    warnings_html = ""
    if over_retention:
        warnings_html += f"""
        <div class="warning-box">
            <strong>⚠ Working Memory Over Retention Window</strong><br>
            {len(over_retention)} run(s) have not been touched in over 14 days and may need cleanup.
        </div>
"""
    if not config:
        warnings_html += """
        <div class="warning-box">
            <strong>⚠ Configuration Missing</strong><br>
            Run <code>acs-init-context</code> to set up context routing.
        </div>
"""
    if not warnings_html:
        warnings_html = '<p style="color:var(--muted);">No warnings</p>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="generated" content="{metadata['timestamp'].split('T')[0]}">
    <meta name="source-revision" content="{metadata['commit']}">
    <meta name="view-kind" content="living">
    <title>Context Status Dashboard</title>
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
            border-left: 4px solid #4b82c9;
        }}
        .header h1 {{ font-size: 1.75rem; margin-bottom: 0.5rem; }}
        .metadata {{ font-size: 0.875rem; color: #666; }}
        .authority {{
            margin-top: 0.5rem;
            padding: 0.75rem;
            background: #fef3c7;
            border-radius: 4px;
            font-size: 0.875rem;
        }}
        .card {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            border-left: 4px solid #e5e7eb;
        }}
        .card h2 {{ font-size: 1.25rem; margin-bottom: 1rem; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; }}
        th {{ text-align: left; padding: 0.75rem; background: #f9fafb; font-weight: 600; border-bottom: 2px solid #e5e7eb; }}
        td {{ padding: 0.75rem; border-bottom: 1px solid #e5e7eb; vertical-align: top; }}
        tr:last-child td {{ border-bottom: none; }}
        .basis {{ color: #666; font-size: 0.8rem; }}
        .badge {{
            display: inline-block;
            padding: 0.25rem 0.625rem;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            margin-left: 0.5rem;
        }}
        .badge.warning {{ background: #fef3c7; color: #92400e; }}
        .warning-box {{
            padding: 1rem;
            background: #fef3c7;
            border-left: 4px solid #f59e0b;
            border-radius: 4px;
            margin-bottom: 1rem;
        }}
        code {{ font-family: 'SF Mono', Monaco, monospace; font-size: 0.85rem; background: #f3f4f6; padding: 0.125rem 0.375rem; border-radius: 3px; }}
        a {{ color: #3b6db5; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        @media (prefers-color-scheme: dark) {{
            body {{ background: #1a1a1a; color: #e5e5e5; }}
            .header, .card {{ background: #262626; }}
            .metadata, .basis {{ color: #a3a3a3; }}
            .authority, .warning-box {{ background: #422006; color: #fef3c7; }}
            th {{ background: #1c1c1c; }}
            td {{ border-color: #404040; }}
            code {{ background: #1c1c1c; }}
            a {{ color: #8fb4e8; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Context Status Dashboard</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']} | Source: docs/agents/memory.md @ {metadata['commit']}
        </div>
        <div class="authority">
            <strong>Authority:</strong> This is a derived view. For the authoritative configuration, see docs/agents/memory.md in the repository.
        </div>
    </div>

    <div class="card">
        <h2>Current Configuration</h2>
        <table>
            <tbody>
{config_rows}
                <tr>
                    <td><strong>Status</strong></td>
                    <td><code>{config_status}</code></td>
                </tr>
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Active Runs</h2>
        <table>
            <thead>
                <tr>
                    <th>Run ID</th>
                    <th>Change</th>
                    <th>Status</th>
                    <th>Last Updated</th>
                </tr>
            </thead>
            <tbody>
{runs_rows}
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Recent Syncs</h2>
        <table>
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Report</th>
                </tr>
            </thead>
            <tbody>
{syncs_rows}
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Warnings</h2>
{warnings_html}
    </div>

</body>
</html>
"""
    return html


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "context-status.html"

    html = generate_context_status()
    output_file.write_text(html)

    print(f"Generated: {output_file}")
