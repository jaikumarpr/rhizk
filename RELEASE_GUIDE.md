# Release Guide - GitHub & PyPI

Complete guide for releasing rhizk to PyPI using GitHub releases and automated workflows.

---

## 📋 Table of Contents

1. [Initial Setup](#initial-setup)
2. [Manual Release (First Time)](#manual-release-first-time)
3. [Automated Release (GitHub Actions)](#automated-release-github-actions)
4. [Release Checklist](#release-checklist)
5. [Troubleshooting](#troubleshooting)

---

## Initial Setup

### 1. PyPI Account Setup

**Create Accounts:**
- Production: https://pypi.org/account/register/
- Testing: https://test.pypi.org/account/register/

**Generate API Token:**
1. Go to https://pypi.org/manage/account/
2. Scroll to "API tokens"
3. Click "Add API token"
4. Name: `rhizk-github-actions`
5. Scope: "Entire account" (or project-specific after first upload)
6. **Copy the token** (starts with `pypi-...`)

⚠️ **Save this token securely - you won't see it again!**

### 2. GitHub Repository Setup

**Add PyPI Token to GitHub Secrets:**
1. Go to your GitHub repository
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `PYPI_API_TOKEN`
5. Value: Paste your PyPI token (the one starting with `pypi-...`)
6. Click **Add secret**

**Enable GitHub Actions:**
1. Go to **Settings** → **Actions** → **General**
2. Under "Actions permissions", select **Allow all actions and reusable workflows**
3. Save

---

## Manual Release (First Time)

For your first release, it's recommended to do it manually to understand the process.

### Step 1: Prepare the Release

```bash
# 1. Ensure you're on main branch and up to date
git checkout main
git pull origin main

# 2. Update version in files (for next release, e.g., 0.2.0)
# Edit: pyproject.toml
# Edit: src/rhizk/__init__.py

# 3. Update CHANGELOG.md
# Move [Unreleased] changes to [0.2.0] - YYYY-MM-DD
# Add release date

# 4. Commit version bump
git add pyproject.toml src/rhizk/__init__.py CHANGELOG.md
git commit -m "chore: bump version to 0.2.0"
git push origin main
```

### Step 2: Build the Package

```bash
# Install build tools
pip install --upgrade build twine

# Clean old builds
rm -rf dist/ build/ *.egg-info

# Build source and wheel distributions
python -m build

# Verify build
ls -lh dist/
# Should see:
# rhizk-0.2.0.tar.gz
# rhizk-0.2.0-py3-none-any.whl
```

### Step 3: Test the Build

```bash
# Check package integrity
twine check dist/*
# Should show: PASSED for both files

# Test installation locally
pip install dist/rhizk-0.2.0-py3-none-any.whl

# Verify import
python -c "from rhizk import __version__; print(__version__)"
# Should output: 0.2.0

# Run a quick test
python examples/example_01_milestones.py
```

### Step 4: Upload to TestPyPI (Optional but Recommended)

```bash
# Upload to TestPyPI first
twine upload --repository testpypi dist/*

# You'll be prompted for credentials:
# Username: __token__
# Password: your-testpypi-token (create one at test.pypi.org)

# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple rhizk==0.2.0

# Verify it works
python -c "from rhizk import Schedule; print('OK')"
```

### Step 5: Upload to PyPI

```bash
# Upload to production PyPI
twine upload dist/*

# You'll be prompted for credentials:
# Username: __token__
# Password: your-pypi-token

# Wait 1-2 minutes for propagation

# Verify on PyPI
# Visit: https://pypi.org/project/rhizk/

# Test installation
pip install --upgrade rhizk
python -c "from rhizk import __version__; print(__version__)"
```

### Step 6: Create GitHub Release

```bash
# 1. Create and push git tag
git tag -a v0.2.0 -m "Release version 0.2.0"
git push origin v0.2.0

# 2. Create GitHub Release (via web interface)
```

**On GitHub:**
1. Go to your repository
2. Click **Releases** → **Draft a new release**
3. Click **Choose a tag** → Select `v0.2.0` (or type to create)
4. Release title: `v0.2.0`
5. Description: Copy from CHANGELOG.md
6. Click **Publish release**

---

## Automated Release (GitHub Actions)

After the first manual release, use GitHub Actions for subsequent releases.

### Workflow Overview

The automated workflow (`.github/workflows/publish-to-pypi.yml`) will:
1. ✅ Trigger when you create a GitHub Release
2. ✅ Checkout code
3. ✅ Build the package
4. ✅ Run quality checks
5. ✅ Publish to PyPI automatically

### Release Process (Automated)

#### Step 1: Prepare Version Bump

```bash
# 1. Create a release branch
git checkout -b release/0.2.0

# 2. Update version numbers
# pyproject.toml: version = "0.2.0"
# src/rhizk/__init__.py: __version__ = "0.2.0"

# 3. Update CHANGELOG.md
# Change [Unreleased] to [0.2.0] - 2025-MM-DD
# Add details of what changed

# 4. Commit and push
git add .
git commit -m "chore: prepare release 0.2.0"
git push origin release/0.2.0

# 5. Create Pull Request
# Title: "Release 0.2.0"
# Merge to main
```

#### Step 2: Create GitHub Release

**Option A: Via GitHub Web Interface**

1. Go to https://github.com/YOUR_USERNAME/rhizk/releases
2. Click **Draft a new release**
3. **Choose a tag**: Type `v0.2.0` (create new tag)
4. **Target**: `main`
5. **Release title**: `v0.2.0` or `Release 0.2.0`
6. **Description**: Copy from CHANGELOG.md

```markdown
## What's New in 0.2.0

### Added
- Feature 1
- Feature 2

### Changed
- Improvement 1

### Fixed
- Bug fix 1

### Documentation
- Enhanced examples

Full Changelog: https://github.com/YOUR_USERNAME/rhizk/blob/main/CHANGELOG.md
```

7. ✅ Check **Set as the latest release**
8. Click **Publish release**

**Option B: Via GitHub CLI**

```bash
# Install GitHub CLI if needed
# macOS: brew install gh
# Login: gh auth login

# Create release
gh release create v0.2.0 \
  --title "Release 0.2.0" \
  --notes-file CHANGELOG.md \
  --latest

# Or with notes inline
gh release create v0.2.0 \
  --title "Release 0.2.0" \
  --notes "See CHANGELOG.md for details"
```

#### Step 3: Monitor Automated Workflow

1. Go to **Actions** tab in GitHub
2. Watch "Publish to PyPI" workflow
3. Should complete in ~2-3 minutes
4. If successful: ✅ Package is live on PyPI!

#### Step 4: Verify Release

```bash
# Wait 2-3 minutes after workflow completes

# Install from PyPI
pip install --upgrade rhizk

# Verify version
python -c "from rhizk import __version__; print(__version__)"
# Should output: 0.2.0

# Check PyPI page
open https://pypi.org/project/rhizk/
```

---

## Release Checklist

### Pre-Release (Do Once)

- [ ] Create PyPI account
- [ ] Generate PyPI API token
- [ ] Add `PYPI_API_TOKEN` to GitHub secrets
- [ ] Verify GitHub Actions are enabled
- [ ] First release done manually to verify setup

### For Each Release

#### Preparation
- [ ] All tests passing locally: `pytest tests/ -v`
- [ ] All features documented
- [ ] Examples updated and working
- [ ] CHANGELOG.md updated with changes
- [ ] Version bumped in `pyproject.toml`
- [ ] Version bumped in `src/rhizk/__init__.py`
- [ ] README.md updated if needed

#### Quality Checks
- [ ] Run full test suite: `pytest tests/ -v`
- [ ] Check test coverage: `pytest tests/ --cov=src/rhizk`
- [ ] Run linter: `ruff check src/rhizk`
- [ ] Type check: `mypy src/rhizk` (if configured)
- [ ] Build succeeds: `python -m build`
- [ ] Package check passes: `twine check dist/*`

#### Release
- [ ] Commit version bump: `git commit -m "chore: bump version to X.Y.Z"`
- [ ] Push to main: `git push origin main`
- [ ] Create git tag: `git tag vX.Y.Z`
- [ ] Push tag: `git push origin vX.Y.Z`
- [ ] Create GitHub Release (triggers automated PyPI publish)
- [ ] Wait for GitHub Actions workflow to complete
- [ ] Verify on PyPI: https://pypi.org/project/rhizk/
- [ ] Test installation: `pip install --upgrade rhizk`

#### Post-Release
- [ ] Announce on social media/blog
- [ ] Update documentation site (if applicable)
- [ ] Close milestone on GitHub (if using)
- [ ] Create next milestone
- [ ] Start [Unreleased] section in CHANGELOG.md

---

## Version Numbering (Semantic Versioning)

Format: `MAJOR.MINOR.PATCH` (e.g., `0.2.1`)

- **MAJOR** (0.x.x → 1.x.x): Breaking changes, incompatible API changes
- **MINOR** (0.2.x → 0.3.x): New features, backward-compatible
- **PATCH** (0.2.1 → 0.2.2): Bug fixes, backward-compatible

**Examples:**
- `0.1.0` → `0.1.1`: Bug fix
- `0.1.0` → `0.2.0`: New feature (milestones added)
- `0.9.0` → `1.0.0`: Stable release, API frozen

**Current Status:**
- Version: `0.1.0` (Alpha)
- Next minor: `0.2.0` (when adding new features)
- Next patch: `0.1.1` (for bug fixes only)

---

## Troubleshooting

### Issue: GitHub Action Fails

**Error: "Invalid credentials"**
```
Solution:
1. Check PYPI_API_TOKEN secret is set correctly
2. Regenerate PyPI token if needed
3. Update GitHub secret
4. Re-run workflow
```

**Error: "Package already exists"**
```
Solution:
- You cannot re-upload the same version
- Bump version number and try again
- PyPI versions are immutable
```

### Issue: Build Fails

```bash
# Clean everything
rm -rf dist/ build/ *.egg-info src/rhizk.egg-info

# Reinstall build tools
pip install --upgrade build twine

# Try build again
python -m build
```

### Issue: Import Fails After Install

```bash
# Uninstall completely
pip uninstall rhizk -y

# Clear pip cache
pip cache purge

# Reinstall
pip install rhizk

# Try import
python -c "from rhizk import Schedule"
```

### Issue: Wrong Version Installed

```bash
# Check installed version
pip show rhizk

# Force upgrade
pip install --upgrade --force-reinstall rhizk

# Or install specific version
pip install rhizk==0.2.0
```

### Issue: GitHub Actions Not Triggering

**Check:**
1. Workflow file is in `.github/workflows/`
2. Workflow syntax is correct (YAML)
3. Actions are enabled in repository settings
4. Release was "published" (not "draft")

**Debug:**
```bash
# Check workflow file exists
ls -la .github/workflows/

# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('.github/workflows/publish-to-pypi.yml'))"
```

---

## Advanced: Using GitHub CLI for Releases

### Install GitHub CLI

```bash
# macOS
brew install gh

# Linux
# See: https://github.com/cli/cli/blob/trunk/docs/install_linux.md

# Windows
# See: https://github.com/cli/cli/releases
```

### Authenticate

```bash
gh auth login
# Follow prompts
```

### Create Release

```bash
# Simple release
gh release create v0.2.0 --title "Release 0.2.0" --notes "Bug fixes and improvements"

# With changelog
gh release create v0.2.0 --title "Release 0.2.0" --notes-file CHANGELOG.md

# With assets (optional)
gh release create v0.2.0 \
  --title "Release 0.2.0" \
  --notes-file CHANGELOG.md \
  dist/rhizk-0.2.0.tar.gz \
  dist/rhizk-0.2.0-py3-none-any.whl
```

### List Releases

```bash
# View all releases
gh release list

# View specific release
gh release view v0.2.0
```

### Delete Release (if needed)

```bash
# Delete release (keeps tag)
gh release delete v0.2.0 --yes

# Delete tag
git push --delete origin v0.2.0
git tag -d v0.2.0
```

---

## Quick Reference

### Version Bump Script

Create `scripts/bump_version.sh`:

```bash
#!/bin/bash
# Usage: ./scripts/bump_version.sh 0.2.0

NEW_VERSION=$1

if [ -z "$NEW_VERSION" ]; then
  echo "Usage: $0 <version>"
  exit 1
fi

echo "Bumping version to $NEW_VERSION..."

# Update pyproject.toml
sed -i.bak "s/version = \".*\"/version = \"$NEW_VERSION\"/" pyproject.toml

# Update __init__.py
sed -i.bak "s/__version__ = \".*\"/__version__ = \"$NEW_VERSION\"/" src/rhizk/__init__.py

# Remove backup files
rm pyproject.toml.bak src/rhizk/__init__.py.bak

echo "✅ Version bumped to $NEW_VERSION"
echo "Next steps:"
echo "1. Update CHANGELOG.md"
echo "2. git add ."
echo "3. git commit -m 'chore: bump version to $NEW_VERSION'"
echo "4. git push origin main"
echo "5. Create GitHub release"
```

Make it executable:
```bash
chmod +x scripts/bump_version.sh
```

### Full Release Command Sequence

```bash
# 1. Bump version
./scripts/bump_version.sh 0.2.0

# 2. Update changelog
vim CHANGELOG.md

# 3. Commit and push
git add .
git commit -m "chore: release 0.2.0"
git push origin main

# 4. Create and push tag
git tag -a v0.2.0 -m "Release 0.2.0"
git push origin v0.2.0

# 5. Create GitHub release (automated PyPI publish)
gh release create v0.2.0 --title "Release 0.2.0" --notes-file CHANGELOG.md

# Done! Check GitHub Actions and PyPI
```

---

## Summary

**For First Release (0.1.0):**
1. Manual build and upload to understand process
2. Set up GitHub secrets
3. Create GitHub release

**For Subsequent Releases:**
1. Update version numbers
2. Update CHANGELOG.md
3. Commit and push
4. Create GitHub Release
5. Automated workflow publishes to PyPI
6. Verify and announce

**Key URLs:**
- PyPI Package: https://pypi.org/project/rhizk/
- GitHub Releases: https://github.com/YOUR_USERNAME/rhizk/releases
- GitHub Actions: https://github.com/YOUR_USERNAME/rhizk/actions

---

**Happy Releasing! 🚀**

