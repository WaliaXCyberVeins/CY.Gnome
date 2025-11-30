# 🔒 CY.Gnome - Repository Security Scanner

**Developed by:** CY202501 - Rakshit Walia  
**Created by:** CyberVeins

A lightweight and powerful security scanner for GitHub repositories featuring both CLI and beautiful web-based GUI with golden and black professional theme.

- **Minimal setup:** Python 3 and common OSS security CLIs (Bandit, optionally pip-audit, Trivy).
- **Multi-format output:** Markdown, JSON, or plain text.
- **Web GUI:** Beautiful, responsive interface with golden and black theme and smooth animations.
- **Focused on:** Common, high-impact vulnerabilities in open-source projects.

## Installation

1. Ensure you have Python 3.9+ and `git` installed.
2. (Recommended) Install Bandit for Python security scanning:

   ```bash
   pip install bandit
   ```

3. Optionally install additional tools you want to integrate later (e.g., `pip-audit`, `trivy`).

## Usage

### Command-Line Interface

Run the scanner from the command line:

```bash
python scanner.py --repo-url https://github.com/OWNER/REPO --output-format markdown --output-file report.md
```

You can also scan an already-cloned repository:

```bash
python scanner.py --path /path/to/repo --output-format json
```

**Options:**
- `--repo-url`: Public GitHub repository URL to clone and scan
- `--path`: Local path to an existing repository to scan
- `--output-format`: Choose `markdown`, `json`, or `text` (default: `markdown`)
- `--output-file`: Write report to file instead of stdout

### Graphical User Interface

For a user-friendly experience without command-line arguments, use the beautiful web-based GUI:

```bash
python gui.py
```

Then open your browser to `http://localhost:8765`

**GUI Features:**
- **Two scan modes:** Local path or GitHub URL
- **Real-time progress:** Watch the scan unfold with live status updates
- **Multiple output formats:** Choose Markdown, JSON, or plain text
- **Export reports:** Save results directly from the GUI
- **Non-blocking UI:** Scans run in background threads, keeping interface responsive
- **Golden & Black Theme:** Professional, elegant design with smooth animations and glowing effects
- **URL Auto-normalization:** Handles malformed GitHub URLs gracefully (e.g., `https:/` → `https://`)

## How It Works

1. Clones the target public GitHub repository (or uses a local path).
2. Detects languages/configs (currently Python via `*.py` detection).
3. Runs configured open-source tools (currently Bandit for Python code) and collects findings.
4. Normalizes all findings into a common vulnerability model.
5. Emits a concise report in Markdown, JSON, or text.

## Output Format

This section defines the structured JSON output schema. Markdown and text reports are human-friendly renderings of the same data.

### Top-Level Object

```json
{
  "repository": "string",              // e.g. "https://github.com/OWNER/REPO" or local path
  "summary": {
    "total_vulnerabilities": 0,        // integer count
    "by_severity": {                   // map of severity label to count
      "CRITICAL": 0,
      "HIGH": 0,
      "MEDIUM": 0,
      "LOW": 0,
      "UNKNOWN": 0
    },
    "tools_used": ["bandit"]          // array of tool identifiers
  },
  "vulnerabilities": [
    {
      "id": "string",                // normalized ID, e.g. "BANDIT-B101" or upstream ID
      "title": "string",             // short human-readable title
      "severity": "string",          // one of: CRITICAL, HIGH, MEDIUM, LOW, UNKNOWN
      "description": "string",       // detailed description of the issue
      "file_path": "string|null",    // repository-relative path to affected file
      "line": 0,                      // integer line number or null if N/A
      "tool": "string|null",         // source tool, e.g. "bandit", "pip-audit", "trivy"
      "cwe": "string|null",          // CWE identifier if available, e.g. "CWE-79"
      "cvss_score": 0.0,              // numeric CVSS score or null
      "references": ["string"],      // URLs or doc references for more info
      "remediation": "string|null"   // suggested remediation guidance
    }
  ]
}
```

### Sections in Human-Readable Reports

When using `--output-format markdown` or `--output-format text`, the report includes:

1. **Summary**
   - Total vulnerabilities.
   - Counts by severity.
   - Tools used.

2. **Vulnerabilities** (one subsection per finding)
   - Heading: `<SEVERITY> - <title>`
   - Fields:
     - ID
     - Tool
     - Location (`file_path:line` if applicable)
     - Description
     - Suggested remediation (if available)
     - References (if available)

## Extending Scanners

The scanner is designed so you can plug in more tools:

- Add language detectors (e.g., Node.js, Go, Java, Docker/IaC).
- Wire dependency scanners (e.g., `pip-audit`, OWASP Dependency-Check, Trivy) by parsing their JSON outputs into the `Vulnerability` model.
- Enhance remediation hints based on CWE IDs or tool-specific guidance.

For now, the default configuration prioritizes a fast Bandit-based scan for common Python security issues with low setup overhead.
