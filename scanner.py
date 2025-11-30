#!/usr/bin/env python3
from __future__ import annotations

import argparse
import dataclasses
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class Vulnerability:
    """Normalized vulnerability record used across tools."""
    id: str
    title: str
    severity: str
    description: str
    file_path: Optional[str] = None
    line: Optional[int] = None
    tool: Optional[str] = None
    cwe: Optional[str] = None
    cvss_score: Optional[float] = None
    references: List[str] = field(default_factory=list)
    remediation: Optional[str] = None


def run_command(cmd: List[str], cwd: Optional[Path] = None) -> Tuple[int, str, str]:
    """Run a command and return (exit_code, stdout, stderr)."""

    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    stdout, stderr = proc.communicate()
    return proc.returncode, stdout, stderr


def clone_repo(repo_url: str, workdir: Path) -> Path:
    """Clone a public GitHub repository into workdir and return its path."""

    repo_name = repo_url.rstrip("/").split("/")[-1]
    if repo_name.endswith(".git"):
        repo_name = repo_name[: -len(".git")]
    target = workdir / repo_name
    if target.exists():
        raise SystemExit(f"Target directory already exists: {target}")

    code, out, err = run_command(["git", "clone", "--depth", "1", repo_url, str(target)], cwd=workdir)
    if code != 0:
        raise SystemExit(f"git clone failed ({code}): {err or out}")

    return target


def detect_python(repo_root: Path) -> bool:
    """Heuristic: does this repo contain Python code?"""

    return any(repo_root.rglob("*.py"))


def scan_bandit(repo_root: Path) -> List[Vulnerability]:
    """Run Bandit (Python security linter) and normalize results.

    Requires the `bandit` CLI to be installed. If missing or failing, returns [].
    """

    if not shutil.which("bandit"):
        print("[bandit] CLI not found, skipping Bandit scan", file=sys.stderr)
        return []

    cmd = ["bandit", "-r", ".", "-f", "json", "-q"]
    code, out, err = run_command(cmd, cwd=repo_root)

    # Bandit returns 0 (no issues) or 1 (issues found). Treat other codes as failure.
    if code not in (0, 1):
        print(f"[bandit] failed with exit code {code}: {err or out}", file=sys.stderr)
        return []

    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        print("[bandit] could not parse JSON output", file=sys.stderr)
        return []

    results = data.get("results", [])
    vulns: List[Vulnerability] = []

    for issue in results:
        location = issue.get("location") or {}
        filename = location.get("filename")
        line_number = location.get("line_number")

        v = Vulnerability(
            id=f"BANDIT-{issue.get('test_id', 'UNKNOWN')}",
            title=issue.get("test_name") or "Bandit issue",
            severity=(issue.get("issue_severity") or "UNKNOWN").upper(),
            description=issue.get("issue_text") or "",
            file_path=filename,
            line=line_number,
            tool="bandit",
            cwe=None,
            cvss_score=None,
            references=[],
            remediation=None,
        )
        vulns.append(v)

    return vulns


def summarize(vulns: List[Vulnerability]) -> Dict[str, Any]:
    """Build a high-level summary for the report."""

    counts: Dict[str, int] = {}
    tools: set[str] = set()

    for v in vulns:
        sev = (v.severity or "UNKNOWN").upper()
        counts[sev] = counts.get(sev, 0) + 1
        if v.tool:
            tools.add(v.tool)

    return {
        "total_vulnerabilities": len(vulns),
        "by_severity": counts,
        "tools_used": sorted(tools),
    }


def render_markdown(repo_label: str, vulns: List[Vulnerability]) -> str:
    summary = summarize(vulns)
    lines: List[str] = []

    lines.append(f"# Security Scan Report for `{repo_label}`")
    lines.append("")

    lines.append("## Summary")
    lines.append(f"- Total vulnerabilities: {summary['total_vulnerabilities']}")
    for sev, count in summary["by_severity"].items():
        lines.append(f"- {sev.title()}: {count}")
    if summary["tools_used"]:
        lines.append(f"- Tools used: {', '.join(summary['tools_used'])}")
    lines.append("")

    lines.append("## Vulnerabilities")
    if not vulns:
        lines.append("No vulnerabilities were detected by the configured scanners.")
        return "\n".join(lines)

    # Sort roughly by severity label
    severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}

    def sort_key(v: Vulnerability) -> Tuple[int, str]:
        return (-severity_order.get((v.severity or "").upper(), 0), v.title)

    for idx, v in enumerate(sorted(vulns, key=sort_key), start=1):
        lines.append("")
        lines.append(f"### {idx}. {v.severity} - {v.title}")

        if v.id:
            lines.append(f"- ID: `{v.id}`")
        if v.tool:
            lines.append(f"- Tool: `{v.tool}`")
        if v.file_path:
            loc = v.file_path
            if v.line:
                loc = f"{loc}:{v.line}"
            lines.append(f"- Location: `{loc}`")
        if v.description:
            lines.append(f"- Description: {v.description}")
        if v.remediation:
            lines.append(f"- Suggested remediation: {v.remediation}")
        if v.references:
            lines.append("- References:")
            for ref in v.references:
                lines.append(f"  - {ref}")

    return "\n".join(lines)


def render_json(repo_label: str, vulns: List[Vulnerability]) -> str:
    payload = {
        "repository": repo_label,
        "summary": summarize(vulns),
        "vulnerabilities": [dataclasses.asdict(v) for v in vulns],
    }
    return json.dumps(payload, indent=2)


def render_text(repo_label: str, vulns: List[Vulnerability]) -> str:
    # For simplicity, reuse markdown as plain text output
    return render_markdown(repo_label, vulns)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="GitHub repository security scanner")
    parser.add_argument("--repo-url", help="Public GitHub repository URL to clone and scan")
    parser.add_argument("--path", type=str, help="Local path to an existing repository to scan")
    parser.add_argument(
        "--output-format",
        choices=["markdown", "json", "text"],
        default="markdown",
        help="Format of the report (default: markdown)",
    )
    parser.add_argument(
        "--output-file",
        type=str,
        help="Write report to this file instead of stdout",
    )

    args = parser.parse_args(argv)

    # If neither --repo-url nor --path is provided, fall back to a simple
    # interactive prompt so the tool is easier to use for non-CLI users.
    if not args.repo_url and not args.path:
        print("No --repo-url or --path provided. Entering interactive mode...\n")

        repo_url = input(
            "Enter GitHub repository URL (or leave blank to scan a local path): "
        ).strip()

        if repo_url:
            args.repo_url = repo_url
        else:
            local_path = input("Enter local path to repository: ").strip()
            if local_path:
                args.path = local_path

        # Still nothing? Fail with the same error as before.
        if not args.repo_url and not args.path:
            parser.error("Specify either --repo-url or --path")

        # Optionally let the user choose the output format.
        fmt = input(
            "Output format [markdown/json/text] (default: markdown): "
        ).strip().lower()
        if fmt:
            if fmt not in {"markdown", "json", "text"}:
                parser.error("Invalid output format. Use markdown, json, or text.")
            args.output_format = fmt

    tmp_dir: Optional[tempfile.TemporaryDirectory[str]] = None

    try:
        if args.repo_url:
            tmp_dir = tempfile.TemporaryDirectory(prefix="ghscan-")
            repo_root = clone_repo(args.repo_url, Path(tmp_dir.name))
            repo_label = args.repo_url
        else:
            repo_root = Path(args.path).resolve()
            repo_label = str(repo_root)

        if not repo_root.exists():
            raise SystemExit(f"Repository path does not exist: {repo_root}")

        vulns: List[Vulnerability] = []

        # Python static analysis via Bandit
        if detect_python(repo_root):
            vulns.extend(scan_bandit(repo_root))

        # TODO: add dependency and multi-language scanners (e.g., pip-audit, Trivy, etc.)

        if args.output_format == "markdown":
            report = render_markdown(repo_label, vulns)
        elif args.output_format == "json":
            report = render_json(repo_label, vulns)
        else:
            report = render_text(repo_label, vulns)

        if args.output_file:
            Path(args.output_file).write_text(report, encoding="utf-8")
        else:
            print(report)

        return 0
    finally:
        if tmp_dir is not None:
            tmp_dir.cleanup()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
