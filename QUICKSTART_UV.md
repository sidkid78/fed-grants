# Quick Start Guide for UV

## ⚡ Setup with UV (Recommended)

Since you're using `uv`, here's the fastest way to get started:

### 1. Sync Dependencies

```bash
# Install all dependencies
uv sync

# Or if you want dev dependencies too
uv sync --all-extras
```

### 2. Run Examples

```bash
# Run using uv (automatically uses the right environment)
uv run python examples/basic_usage.py

# Or activate the environment and run normally
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

python examples/basic_usage.py
```

### 3. Start the API Server

```bash
uv run python main.py

# Or with the environment activated
python main.py
```

### 4. Run Tests

```bash
uv run pytest

# Or with coverage
uv run pytest --cov=app --cov-report=html
```

## 🚀 Complete Workflow

```bash
# 1. Sync dependencies
uv sync

# 2. Verify installation
uv run python verify_installation.py

# 3. Run examples
uv run python examples/basic_usage.py

# 4. Start API server (in background or new terminal)
uv run python main.py

# 5. Run tests
uv run pytest
```

## 📦 Alternative: Install in Editable Mode

```bash
# Install the package in editable mode
uv pip install -e .

# Now you can run from anywhere without 'uv run'
python examples/basic_usage.py
python main.py
pytest
```

## 🛠️ UV Commands Cheat Sheet

```bash
# Install dependencies
uv sync

# Add a new dependency
uv add package-name

# Add a dev dependency
uv add --dev pytest

# Remove a dependency
uv remove package-name

# Run a script
uv run python script.py

# Run with specific Python version
uv run --python 3.11 python script.py

# Update dependencies
uv sync --upgrade

# Show installed packages
uv pip list
```

## ✅ Verify Everything Works

```bash
uv run python verify_installation.py
```

Expected output:
```
✓ Structure            PASSED
✓ Dependencies         PASSED
✓ Imports              PASSED
✓ Sample Data          PASSED
✓ Functionality        PASSED
```

## 🎯 Quick Test

```python
# test_quick.py
from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow

gdm = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")

result = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile={
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
)

print(f"Status: {result['status']}")
print(f"Session ID: {result['session_id']}")
print(f"Programs found: {len(result['discovery_results'])}")
```

Run it:
```bash
uv run python test_quick.py
```

## 🐛 Troubleshooting

### Issue: Module not found

**Solution 1** (Recommended):
```bash
uv pip install -e .
```

**Solution 2**:
Always use `uv run`:
```bash
uv run python examples/basic_usage.py
```

### Issue: Dependencies not installing

```bash
# Clean and reinstall
rm -rf .venv  # or Remove-Item -Recurse -Force .venv on Windows
uv sync
```

### Issue: Wrong Python version

```bash
# Use specific Python version
uv venv --python 3.11
uv sync
```

## 📚 API Documentation

Once the server is running:

```bash
uv run python main.py
```

Visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔄 Development Workflow

```bash
# 1. Make changes to code
# 2. Run tests
uv run pytest

# 3. Test manually
uv run python examples/basic_usage.py

# 4. Check linting (if you add ruff)
uv run ruff check .

# 5. Format code (if you add ruff)
uv run ruff format .
```

## 🎨 Optional: Add Ruff for Linting

```bash
uv add --dev ruff

# Create ruff config
cat > ruff.toml << 'EOF'
line-length = 100
target-version = "py310"

[lint]
select = ["E", "F", "I"]
ignore = []
EOF

# Run linting
uv run ruff check .
uv run ruff format .
```

## 📊 Run with Different Datasets

```bash
# Use the sample data (10 programs)
uv run python examples/basic_usage.py

# Use the full dataset (2500+ programs)
# Edit examples/basic_usage.py to use:
# gdm = GrantDiscoveryModule(dataset_path="data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv")
```

## 🚀 Production Deployment

When ready for production:

```bash
# Export requirements.txt for traditional deployments
uv pip compile pyproject.toml -o requirements.txt

# Or build a wheel
uv build

# Or create a Docker image
# (Add Dockerfile using 'uv sync' in the build process)
```

## 💡 Pro Tips

1. **Always use `uv run`** for one-off scripts
2. **Install in editable mode** (`uv pip install -e .`) for development
3. **Use `uv sync`** after pulling changes
4. **Check `uv.lock`** into version control
5. **Use `--all-extras`** to install dev dependencies

---

**With UV, everything is faster and simpler!** ⚡

Need help? Check:
- Main README: `README.md`
- Usage Guide: `USAGE.md`
- Full Report: `IMPLEMENTATION_REPORT.md`

