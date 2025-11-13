# Installation Guide

Complete installation instructions for undetected-chromedriver.

## Table of Contents
- [Quick Install](#quick-install)
- [Requirements](#requirements)
- [Installation Methods](#installation-methods)
- [Docker Installation](#docker-installation)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

## Quick Install

```bash
pip install undetected-chromedriver
```

That's it! The package will automatically download and patch the appropriate ChromeDriver for your system.

## Requirements

### Python Version
- **Python 3.6 or higher** (Python 3.8+ recommended)

### System Requirements

#### Chrome Browser
You need Google Chrome or Chromium installed:

**Windows:**
- Download from: https://www.google.com/chrome/
- Or use existing Chrome installation

**macOS:**
```bash
# Using Homebrew
brew install --cask google-chrome
```

**Linux (Ubuntu/Debian):**
```bash
wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
sudo apt-get update
sudo apt-get install google-chrome-stable
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install google-chrome-stable
```

## Installation Methods

### Method 1: PyPI (Recommended)

Install the latest stable release:
```bash
pip install undetected-chromedriver
```

Upgrade to latest version:
```bash
pip install --upgrade undetected-chromedriver
```

### Method 2: GitHub (Latest Development)

Install directly from GitHub main branch:
```bash
pip install git+https://github.com/ultrafunkamsterdam/undetected-chromedriver@master
```

Install specific branch:
```bash
pip install git+https://github.com/ultrafunkamsterdam/undetected-chromedriver@branchname
```

### Method 3: Local Development

Clone and install in editable mode:
```bash
git clone https://github.com/ultrafunkamsterdam/undetected-chromedriver.git
cd undetected-chromedriver
pip install -e .
```

### Method 4: Virtual Environment (Recommended for Projects)

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install
pip install undetected-chromedriver
```

## Docker Installation

For Docker-based installations, see **[DOCKER.md](DOCKER.md)** for complete instructions.

Quick start:
```bash
docker-compose up -d
```

## Dependencies

The following packages are automatically installed:

- `selenium>=4.9.0` - WebDriver framework
- `requests` - HTTP library
- `websockets` - WebSocket support

## Verification

### Verify Installation

```bash
python -c "import undetected_chromedriver as uc; print(uc.__version__)"
```

### Test Basic Functionality

Create a file `test_install.py`:

```python
import undetected_chromedriver as uc

driver = uc.Chrome()
driver.get('https://www.google.com')
print(f"Page title: {driver.title}")
driver.quit()
print("✓ Installation successful!")
```

Run it:
```bash
python test_install.py
```

## Troubleshooting

### Issue: "Chrome version not found"

**Solution:**
Specify Chrome version explicitly:
```python
driver = uc.Chrome(version_main=120)  # Use your Chrome version
```

Check your Chrome version:
- Chrome menu → Help → About Google Chrome
- Or visit: `chrome://version/`

### Issue: "ChromeDriver not found"

**Solution:**
The package should auto-download ChromeDriver. If it fails:

1. Check internet connection
2. Manually specify path:
```python
driver = uc.Chrome(driver_executable_path='/path/to/chromedriver')
```

### Issue: "Permission denied" (Linux/macOS)

**Solution:**
```bash
chmod +x ~/.local/share/undetected_chromedriver/chromedriver_*
```

### Issue: "Session not created" error

**Cause:** ChromeDriver version doesn't match Chrome browser version

**Solution:**
```python
# Let it auto-detect
driver = uc.Chrome()

# Or specify manually
driver = uc.Chrome(version_main=120)
```

### Issue: Import Error

**Error:** `ModuleNotFoundError: No module named 'undetected_chromedriver'`

**Solutions:**
1. Ensure you're in correct virtual environment
2. Reinstall: `pip install --force-reinstall undetected-chromedriver`
3. Check Python path: `python -m pip show undetected-chromedriver`

### Issue: SSL Certificate Errors

**Solution:**
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org undetected-chromedriver
```

### Issue: Proxy Issues

**Solution:**
Set proxy for pip:
```bash
pip install --proxy http://proxy.server:port undetected-chromedriver
```

## Platform-Specific Notes

### Windows

- Chrome is typically installed in: `C:\Program Files\Google\Chrome\Application\chrome.exe`
- If using Windows Subsystem for Linux (WSL), install Chrome in WSL environment

### macOS

- Chrome location: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- On M1/M2 Macs, both ARM and Intel versions work

### Linux

**Headless Servers:**
If running on a server without a display, you need Xvfb:

```bash
# Ubuntu/Debian
sudo apt-get install xvfb

# Use with Chrome
xvfb-run python your_script.py
```

**Or use headless mode:**
```python
options = uc.ChromeOptions()
options.add_argument('--headless=new')
driver = uc.Chrome(options=options)
```

## Uninstallation

```bash
pip uninstall undetected-chromedriver
```

Clean up downloaded drivers:
```bash
rm -rf ~/.local/share/undetected_chromedriver/
```

## Next Steps

- Read [DOCKER.md](DOCKER.md) for Docker setup
- Check [example/example.py](example/example.py) for usage examples
- Visit [GitHub Discussions](https://github.com/ultrafunkamsterdam/undetected-chromedriver/discussions) for help

## Getting Help

If you encounter issues:

1. Check [Troubleshooting](#troubleshooting) section above
2. Search [GitHub Issues](https://github.com/ultrafunkamsterdam/undetected-chromedriver/issues)
3. Ask in [GitHub Discussions](https://github.com/ultrafunkamsterdam/undetected-chromedriver/discussions)
4. Provide system info when asking for help:
   - OS and version
   - Python version: `python --version`
   - Chrome version
   - Error message and full traceback
