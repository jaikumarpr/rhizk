# Publishing Rhizk to PyPI

This guide explains how to build and publish rhizk to PyPI.

## Prerequisites

1. **PyPI Account**: Create accounts on:
   - https://test.pypi.org (for testing)
   - https://pypi.org (for production)

2. **API Tokens**: Generate API tokens:
   - Go to Account Settings → API tokens
   - Create token with "Upload packages" scope
   - Save the token securely

3. **Install build tools**:
   ```bash
   pip install build twine
   ```

## Pre-Publishing Checklist

### ✅ Version and Metadata

- [ ] Update version in `pyproject.toml`
- [ ] Update version in `src/rhizk/__init__.py`
- [ ] Update `CHANGELOG.md` with release notes
- [ ] Update README.md if needed

### ✅ Code Quality

```bash
# Run all tests
pytest tests/ -v

# Check test coverage
pytest tests/ --cov=src/rhizk --cov-report=term-missing

# Lint code
ruff check src/rhizk

# Type check
mypy src/rhizk
```

### ✅ Documentation

- [ ] README.md is up to date
- [ ] Examples work correctly
- [ ] CHANGELOG.md has release notes
- [ ] CONTRIBUTING.md is current

### ✅ Clean Repository

```bash
# Remove build artifacts
rm -rf dist/ build/ *.egg-info

# Clean Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

## Building the Package

### 1. Build Source and Wheel Distributions

```bash
python -m build
```

This creates:
- `dist/rhizk-0.1.0.tar.gz` (source distribution)
- `dist/rhizk-0.1.0-py3-none-any.whl` (wheel distribution)

### 2. Check the Build

```bash
# Inspect the wheel
unzip -l dist/rhizk-*.whl

# Check package metadata
twine check dist/*
```

Expected output:
```
Checking dist/rhizk-0.1.0.tar.gz: PASSED
Checking dist/rhizk-0.1.0-py3-none-any.whl: PASSED
```

## Testing the Package

### Option 1: Test with TestPyPI

```bash
# Upload to TestPyPI
twine upload --repository testpypi dist/*

# Install from TestPyPI
pip install --index-url https://test.pypi.org/simple/ rhizk

# Test the installation
python -c "from rhizk import Schedule; print('OK')"
```

### Option 2: Local Installation Test

```bash
# Install from local build
pip install dist/rhizk-*.whl

# Test
python -c "from rhizk import Schedule, MonteCarloSimulator"
python examples/example_01_milestones.py
```

## Publishing to PyPI

### Production Release

```bash
# Upload to PyPI
twine upload dist/*
```

You'll be prompted for:
- Username: `__token__`
- Password: Your API token (pypi-...)

### Verify Publication

```bash
# Wait a minute for propagation, then:
pip install rhizk==0.1.0

# Test
python -c "from rhizk import __version__; print(__version__)"
```

Visit: https://pypi.org/project/rhizk/

## Automated Publishing with GitHub Actions

Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  build-and-publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install build twine
      
      - name: Build package
        run: python -m build
      
      - name: Check package
        run: twine check dist/*
      
      - name: Publish to PyPI
        env:
          TWINE_USERNAME: __token__
          TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
        run: twine upload dist/*
```

Then:
1. Add `PYPI_API_TOKEN` to GitHub repository secrets
2. Create a release on GitHub
3. Automatic publish to PyPI

## Post-Publication Checklist

- [ ] Verify package appears on PyPI
- [ ] Test installation: `pip install rhizk`
- [ ] Update GitHub release with changelog
- [ ] Create git tag: `git tag v0.1.0`
- [ ] Push tag: `git push origin v0.1.0`
- [ ] Announce on social media/blog

## Version Bumping

For the next release:

```bash
# Update version numbers
# pyproject.toml: version = "0.2.0"
# src/rhizk/__init__.py: __version__ = "0.2.0"

# Update CHANGELOG.md
# Add [0.2.0] - YYYY-MM-DD section

# Commit
git add .
git commit -m "chore: bump version to 0.2.0"

# Tag
git tag v0.2.0
git push origin main --tags
```

## Troubleshooting

### Build Fails

```bash
# Check pyproject.toml syntax
python -c "import tomllib; tomllib.load(open('pyproject.toml', 'rb'))"

# Ensure all files are tracked
git status
```

### Upload Fails

**Error**: "File already exists"
- You cannot re-upload the same version
- Bump the version number

**Error**: "Invalid credentials"
- Check your API token
- Use `__token__` as username
- Ensure token has upload permissions

### Import Fails After Install

```bash
# Check installation
pip show rhizk

# Check imports
python -c "import rhizk; print(rhizk.__version__)"

# Check for conflicting packages
pip list | grep rhizk
```

## Best Practices

1. **Always test on TestPyPI first**
2. **Use semantic versioning** (MAJOR.MINOR.PATCH)
3. **Keep CHANGELOG.md updated**
4. **Tag releases in git**
5. **Never delete published releases** (PyPI doesn't allow it)
6. **Use API tokens, not passwords**

## Quick Release Workflow

```bash
# 1. Prepare
./scripts/prepare_release.sh 0.2.0  # (create this script)

# 2. Build
python -m build

# 3. Check
twine check dist/*

# 4. Test (optional)
twine upload --repository testpypi dist/*

# 5. Publish
twine upload dist/*

# 6. Tag
git tag v0.2.0
git push origin v0.2.0
```

---

**Current Version**: 0.1.0  
**Last Updated**: November 10, 2025  
**Status**: Ready for PyPI publication ✅

