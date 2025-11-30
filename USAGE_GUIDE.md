# CY.Gnome - Usage Guide

Welcome to CY.Gnome, the professional security scanner for GitHub repositories. This guide will help you get started with both the command-line interface (CLI) and the web-based graphical user interface (GUI).

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [CLI Usage](#cli-usage)
3. [GUI Usage](#gui-usage)
4. [Understanding Your Results](#understanding-your-results)
5. [FAQs](#faqs)

---

## Quick Start

### Installation

Before using CY.Gnome, ensure you have:

1. **Python 3.9 or higher** installed
2. **Git** installed (for cloning repositories)
3. **Bandit** installed for Python security scanning:

```bash
pip install bandit
```

### First Scan (GUI - Recommended for Beginners)

```bash
python3 gui.py
```

Then open your browser to `http://localhost:8765` and follow the on-screen prompts.

---

## CLI Usage

### For Advanced Users and Automation

The command-line interface is perfect for scripting, CI/CD pipelines, and automation.

### Basic Commands

#### Scan a GitHub Repository

```bash
python3 scanner.py --repo-url https://github.com/OWNER/REPO --output-format markdown --output-file report.md
```

**What this does:**
- Clones the specified GitHub repository
- Scans it for security vulnerabilities
- Saves the report as a Markdown file

#### Scan a Local Repository

```bash
python3 scanner.py --path /path/to/local/repo --output-format json
```

**What this does:**
- Scans an already-cloned repository on your machine
- Outputs results in JSON format to the console

### All Available CLI Options

```
--repo-url URL          Clone and scan a GitHub repository by URL
                        Example: https://github.com/torvalds/linux

--path PATH             Scan a local repository already on your machine
                        Example: /Users/rakshit/projects/my-app

--output-format FORMAT  Choose output format:
                        - markdown (default)
                        - json
                        - text

--output-file FILE      Save report to a file instead of printing to console
                        Example: report.json
```

### CLI Examples

**Example 1: Scan Django with Markdown output**
```bash
python3 scanner.py --repo-url https://github.com/django/django --output-format markdown --output-file django_report.md
```

**Example 2: Scan local project and view JSON output**
```bash
python3 scanner.py --path ~/projects/myapp --output-format json
```

**Example 3: Quick text output to console**
```bash
python3 scanner.py --path ~/projects/myapp --output-format text
```

---

## GUI Usage

### For Everyone - Simple and Intuitive

The web-based GUI is designed for ease of use with a beautiful golden and black interface.

### Starting the GUI

```bash
python3 gui.py
```

You'll see:
```
🚀 CY.Gnome is running!
📱 Open your browser and go to: http://localhost:8765
Press Ctrl+C to stop the server
```

### Step-by-Step: Your First Scan

#### Step 1: Choose Scan Mode

When you open `http://localhost:8765`, you'll see two options:

- **Local Path** - Scan a repository already on your computer
- **GitHub URL** - Scan a public GitHub repository by providing its URL

#### Step 2: Enter Repository Details

**For Local Path:**
- Click the radio button next to "Local Path"
- Enter the full path: `/Users/rakshit/projects/my-app`
- Or use `~` for home: `~/projects/my-app`

**For GitHub URL:**
- Click the radio button next to "GitHub URL"
- Enter the repository URL: `https://github.com/django/django`
- The system auto-corrects common mistakes (e.g., `https:/` → `https://`)

#### Step 3: Choose Output Format

Select how you want to view the results:

- **Markdown** - Beautifully formatted report for reading/sharing
- **JSON** - Structured data for programmatic processing
- **Text** - Plain text, easy to copy-paste

#### Step 4: Start Scanning

- Click the **"Start Scan"** button
- Watch the real-time progress updates
- Results appear automatically when complete

#### Step 5: View and Export Results

- **View in Browser** - Read the report directly
- **Export Report** - Click "Download Report" to save as a file
- **Copy Text** - Select and copy results to clipboard

### GUI Features Explained

| Feature | What It Does |
|---------|-------------|
| **Real-time Progress** | See what the scanner is doing as it runs |
| **Auto URL Correction** | Handles mistyped GitHub URLs gracefully |
| **Multiple Formats** | Switch between Markdown, JSON, and Text |
| **Export Button** | Save reports for sharing or archival |
| **Dark Theme** | Golden text on black background for reduced eye strain |

---

## Understanding Your Results

### Vulnerability Report Structure

#### Header Section
```
Repository: https://github.com/django/django
Summary:
  Total Vulnerabilities: 5
  Critical: 1
  High: 2
  Medium: 2
  Low: 0
Tools Used: bandit
```

#### Vulnerability Details

Each vulnerability includes:

- **ID** - Unique identifier (e.g., B101, B102)
- **Title** - What the issue is
- **Severity** - How serious it is (Critical, High, Medium, Low)
- **Description** - Explanation of the vulnerability
- **Location** - File path and line number
- **Tool** - Which scanner found it (e.g., Bandit)
- **CWE** - Common Weakness Enumeration reference
- **Remediation** - How to fix it
- **References** - Links to more information

### Severity Levels

| Level | Meaning | Action |
|-------|---------|--------|
| **CRITICAL** | Severe security risk, fix immediately | Fix ASAP |
| **HIGH** | Serious vulnerability, prioritize fixes | Fix soon |
| **MEDIUM** | Notable issue, should be addressed | Fix within sprint |
| **LOW** | Minor issue, can be addressed later | Track for later |

### Example Vulnerability

```
🔴 CRITICAL - Hardcoded Secret in Code

ID: BANDIT-B105
Tool: bandit
Location: config/settings.py:42
Severity: CRITICAL
CWE: CWE-798 (Use of Hard-coded Credentials)

Description:
Hardcoded credentials found in source code. This allows attackers
to gain unauthorized access if the code is exposed.

Remediation:
Move secrets to environment variables or use a secrets manager
like Python-dotenv or HashiCorp Vault.

References:
- https://owasp.org/www-community/vulnerabilities/Hardcoded_passwords
- https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
```

---

## FAQs

### Q: Which option should I use - CLI or GUI?

**A:** 
- **Use GUI** if you're new to security scanning or prefer visual interfaces
- **Use CLI** if you want to automate scans, integrate with CI/CD, or script multiple scans

### Q: Can I scan private repositories?

**A:** Currently, CY.Gnome scans only public repositories. For private repos, clone them locally first and use the Local Path option.

### Q: How long does a scan take?

**A:** Depends on the repository size:
- Small repos (< 10 MB): 10-30 seconds
- Medium repos (10-100 MB): 1-3 minutes
- Large repos (> 100 MB): 5+ minutes

### Q: What if I see "Address already in use" error?

**A:** The GUI server is already running. Either:
1. Stop the existing server: `Ctrl+C` in the terminal where it's running
2. Or access it at `http://localhost:8765`

### Q: Can I close the terminal while the GUI is running?

**A:** Yes, after starting `python3 gui.py`, you can close the terminal window. The server will continue running (though you won't see new logs).

### Q: How do I stop the GUI server?

**A:** 
- Press `Ctrl+C` in the terminal where it's running
- Or use: `pkill -f "gui.py"`

### Q: What does the golden and black theme mean?

**A:** The professional golden (#ffd700) and black (#000000) color scheme is the official CY.Gnome branding, created by CyberVeins for a modern, professional appearance.

### Q: I typed a wrong GitHub URL - can it be fixed?

**A:** Yes! CY.Gnome auto-corrects common mistakes:
- `https:/` → `https://`
- Missing `.git` suffix → auto-added
- Extra slashes → removed

### Q: Can I scan multiple repositories?

**A:** You can scan them one at a time using the GUI or write a script for CLI. Each scan completes independently.

### Q: Where are my reports saved?

**A:** 
- **CLI**: You specify the output file with `--output-file`
- **GUI**: Use the "Download Report" button to save to your Downloads folder

### Q: What formats can I export in?

**A:** Three formats available:
- **Markdown** (.md) - Great for documentation and sharing
- **JSON** (.json) - For programmatic processing and analysis
- **Text** (.txt) - Plain text format

---

## Advanced Tips

### Creating a Shell Alias

Make scanning easier by creating a shell alias:

```bash
echo "alias cyscan='python3 /Users/rakshit/Desktop/CY.Scanner/scanner.py'" >> ~/.zshrc
source ~/.zshrc

# Now you can simply type:
cyscan --repo-url https://github.com/django/django
```

### Scanning with CI/CD

Add to your CI/CD pipeline (e.g., GitHub Actions):

```yaml
- name: Security Scan with CY.Gnome
  run: |
    pip install bandit
    python3 scanner.py --path . --output-format json --output-file report.json
```

### Automating Multiple Scans

Create `batch_scan.sh`:

```bash
#!/bin/bash
repos=(
  "https://github.com/django/django"
  "https://github.com/psf/requests"
  "https://github.com/pallets/flask"
)

for repo in "${repos[@]}"; do
  echo "Scanning $repo..."
  python3 scanner.py --repo-url "$repo" --output-format json --output-file "${repo##*/}_report.json"
done
```

---

## Need Help?

- **Issue with the tool**: Check the error message in the terminal
- **Question about a vulnerability**: See the References section in the report
- **Want to report a bug**: Include error messages and the repository URL

---

## Version Information

- **Tool**: CY.Gnome
- **Developer**: Rakshit Walia (CY202501)
- **Organization**: CyberVeins
- **Created**: November 2025

