# Quick Start Guide

## Installation Issues Fixed! ✅

If you encountered `ModuleNotFoundError: No module named 'app'`, this has been resolved.

## 3 Ways to Run the System

### Method 1: Install as Package (Recommended)

```bash
# Install in development mode
pip install -e .

# Now you can run from anywhere
python examples/basic_usage.py
python main.py
pytest
```

### Method 2: Use the Convenience Scripts

```bash
# Run examples (no installation needed)
python run_example.py

# Or run directly (path handling built-in)
python examples/basic_usage.py
```

### Method 3: Set PYTHONPATH

**Windows PowerShell:**
```powershell
$env:PYTHONPATH = (Get-Location).Path
python examples/basic_usage.py
```

**Windows CMD:**
```cmd
set PYTHONPATH=%CD%
python examples/basic_usage.py
```

**Linux/Mac:**
```bash
export PYTHONPATH=$(pwd)
python examples/basic_usage.py
```

## Recommended: Install in Development Mode

For the best experience, install the package in development mode:

```bash
pip install -e .
```

This allows you to:
- Run scripts from any directory
- Make changes that are immediately reflected
- Use proper package imports

## Quick Test

```bash
# Verify everything works
python verify_installation.py

# Start the API server
python main.py

# Run examples
python examples/basic_usage.py

# Run tests
pytest
```

## Troubleshooting

### Still getting import errors?

Make sure you're in the project root directory:

```bash
cd C:\Users\sidki\source\repos\fed_grants
```

Then run:

```bash
pip install -e .
```

### Missing dependencies?

```bash
pip install -r requirements.txt
```

### Check your Python version

```bash
python --version
# Should be 3.8 or higher
```

## What's Been Fixed

✅ Added path handling to `examples/basic_usage.py`  
✅ Created `setup.py` for proper package installation  
✅ Created `run_example.py` convenience script  
✅ Updated all import paths  

## Next Steps

1. Install the package: `pip install -e .`
2. Run examples: `python examples/basic_usage.py`
3. Start the API: `python main.py`
4. Read the docs: `README.md` and `USAGE.md`

---

**You're all set!** 🚀

