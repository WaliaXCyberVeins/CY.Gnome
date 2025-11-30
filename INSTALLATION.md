# CY.Gnome - Complete Installation Guide

Complete step-by-step guide to install and set up CY.Gnome security scanner from scratch.

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Step 1: Install Python](#step-1-install-python)
3. [Step 2: Install Git](#step-2-install-git)
4. [Step 3: Download CY.Gnome](#step-3-download-cygnome)
5. [Step 4: Install Dependencies](#step-4-install-dependencies)
6. [Step 5: Verify Installation](#step-5-verify-installation)
7. [Troubleshooting](#troubleshooting)

---

## System Requirements

Before starting, ensure your system meets these requirements:

- **Operating System**: macOS, Linux, or Windows
- **RAM**: Minimum 2GB (4GB recommended)
- **Disk Space**: At least 500MB free
- **Internet Connection**: Required for scanning GitHub repositories

---

## Step 1: Install Python

### Check if Python is Already Installed

Open your terminal and check:

```bash
python3 --version
```

**Expected output**: `Python 3.9.x` or higher (e.g., Python 3.9.0, 3.10.5, 3.11.0)

### If Python is Not Installed

#### **On macOS**

**Option 1: Using Homebrew (Recommended)**

First, install Homebrew if you don't have it:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Then install Python:

```bash
brew install python@3.9
```

**Option 2: Download from Official Website**

1. Visit: https://www.python.org/downloads/
2. Click "Download Python 3.x.x"
3. Run the installer and follow prompts
4. Verify installation: `python3 --version`

#### **On Linux (Ubuntu/Debian)**

```bash
sudo apt update
sudo apt install python3 python3-pip
python3 --version
```

#### **On Windows**

1. Visit: https://www.python.org/downloads/
2. Download Python 3.9+ installer
3. Run installer
4. **Important**: Check "Add Python to PATH"
5. Click Install
6. Verify: Open Command Prompt and type `python --version`

---

## Step 2: Install Git

Git is required to clone repositories for scanning.

### Check if Git is Installed

```bash
git --version
```

**Expected output**: `git version 2.x.x` or higher

### If Git is Not Installed

#### **On macOS**

```bash
brew install git
```

#### **On Linux (Ubuntu/Debian)**

```bash
sudo apt install git
```

#### **On Windows**

1. Visit: https://git-scm.com/download/win
2. Download and run the installer
3. Follow the installation wizard
4. Verify: `git --version`

---

## Step 3: Download CY.Gnome

### Option A: Clone from GitHub (If Available)

```bash
cd ~/Desktop
git clone https://github.com/CyberVeins/CY.Gnome.git
cd CY.Gnome
```

### Option B: If You Already Have the Files

If you already have the CY.Gnome folder, navigate to it:

```bash
cd /path/to/CY.Gnome
```

Example:
```bash
cd ~/Desktop/CY.Scanner
```

---

## Step 4: Install Dependencies

### What Are Dependencies?

Dependencies are Python libraries that CY.Gnome needs to work. They're listed in `requirements.txt`.

### Install All Required Packages

Navigate to the CY.Gnome directory and run:

```bash
pip3 install -r requirements.txt
```

**What this does:**
- Installs Bandit (Python security scanner)
- Installs any other required libraries

### Expected Output

```
Collecting bandit==1.x.x
Downloading bandit-1.x.x-py3-none-any.whl (xxx kB)
Installing collected packages: bandit
Successfully installed bandit-1.x.x
```

### If pip3 is Not Found

Try using `pip` instead:

```bash
pip install -r requirements.txt
```

### Verify Bandit Installation

```bash
bandit --version
```

**Expected output**: `bandit 1.x.x`

---

## Step 5: Verify Installation

### Check All Components Are Ready

Run this verification script:

```bash
python3 -c "
import sys
print(f'✓ Python: {sys.version}')

try:
    import bandit
    print('✓ Bandit: Installed')
except ImportError:
    print('✗ Bandit: NOT installed')
"
```

**Expected output:**
```
✓ Python: 3.9.x (xxxx, xxxxx)
✓ Bandit: Installed
```

### Test With Sample Scan

Create a test Python file:

```bash
echo 'password = "admin123"' > test_file.py
```

Run CY.Gnome:

```bash
python3 scanner.py --path . --output-format text
```

**Expected output:** Should detect the hardcoded password

Clean up test file:

```bash
rm test_file.py
```

---

## Running CY.Gnome

After successful installation, you can use CY.Gnome in two ways:

### Method 1: GUI (Web Interface) - Easiest

```bash
python3 gui.py
```

Then open your browser to: `http://localhost:8765`

### Method 2: CLI (Command Line) - For Scripts

```bash
python3 scanner.py --repo-url https://github.com/django/django --output-format markdown
```

---

## Troubleshooting

### Problem: "python3: command not found"

**Solution:**
- Python is not installed or not in PATH
- Try: `python --version` (without the 3)
- If still not found, install Python (see Step 1)

### Problem: "No module named 'bandit'"

**Solution:**
```bash
pip3 install bandit
```

Or reinstall all dependencies:
```bash
pip3 install -r requirements.txt
```

### Problem: "Address already in use" when starting GUI

**Solution:**
```bash
pkill -f "gui.py"
sleep 2
python3 gui.py
```

### Problem: Permission denied when running scripts

**Solution:**

Make scripts executable:
```bash
chmod +x scanner.py gui.py
```

### Problem: "git: command not found"

**Solution:**
- Git is not installed
- Install Git (see Step 2)

### Problem: "ModuleNotFoundError: No module named 'scanner'"

**Solution:**
- Make sure you're in the CY.Gnome directory:
```bash
cd /path/to/CY.Gnome
python3 gui.py
```

### Problem: GUI won't open in browser

**Solution:**
- Wait 3-5 seconds after starting `python3 gui.py`
- Manually open: `http://localhost:8765`
- Check if port 8765 is blocked by firewall

---

## System-Specific Installation

### **macOS Complete Setup (Copy & Paste)**

```bash
# 1. Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install Python and Git
brew install python@3.9 git

# 3. Navigate to CY.Gnome
cd ~/Desktop/CY.Scanner

# 4. Install dependencies
pip3 install -r requirements.txt

# 5. Start GUI
python3 gui.py
```

### **Ubuntu/Debian Complete Setup (Copy & Paste)**

```bash
# 1. Update package manager
sudo apt update

# 2. Install Python and Git
sudo apt install python3 python3-pip git

# 3. Navigate to CY.Gnome
cd ~/CY.Gnome

# 4. Install dependencies
pip3 install -r requirements.txt

# 5. Start GUI
python3 gui.py
```

### **Windows Complete Setup**

1. **Install Python**
   - Download from: https://www.python.org/downloads/
   - Run installer, check "Add Python to PATH"

2. **Install Git**
   - Download from: https://git-scm.com/download/win
   - Run installer

3. **Open Command Prompt and run:**
   ```cmd
   cd C:\Users\YourUsername\Desktop\CY.Gnome
   pip install -r requirements.txt
   python gui.py
   ```

4. **Open browser:**
   - Go to: `http://localhost:8765`

---

## Verify Your Setup is Complete

### Checklist

- [ ] Python 3.9+ installed (`python3 --version`)
- [ ] Git installed (`git --version`)
- [ ] CY.Gnome folder downloaded/cloned
- [ ] Dependencies installed (`pip3 install -r requirements.txt` completed)
- [ ] Bandit working (`bandit --version`)
- [ ] GUI starts without errors (`python3 gui.py`)
- [ ] Browser opens to `http://localhost:8765`

If all items are checked, **you're ready to use CY.Gnome!** 🎉

---

## Next Steps

1. **First Scan with GUI**: Start `python3 gui.py` and scan your first repository
2. **Read Usage Guide**: See `USAGE_GUIDE.md` for detailed instructions
3. **Try CLI**: Experiment with command-line options in `README.md`

---

## Getting Help

If you encounter issues:

1. Check the Troubleshooting section above
2. Review error messages carefully
3. Verify all steps completed in order
4. Check that you're in the correct directory

---

## System Information for Support

If you need help, provide this information:

```bash
echo "=== System Info ===" && \
python3 --version && \
git --version && \
pip3 show bandit && \
uname -a
```

Copy the output and share when reporting issues.

---

## Security Note

CY.Gnome scans code for vulnerabilities. Ensure you only scan repositories you have permission to access, and keep your reports secure as they may contain sensitive information.

---

**Version**: 1.0  
**Last Updated**: November 2025  
**Developer**: Rakshit Walia (CY202501)  
**Organization**: CyberVeins
