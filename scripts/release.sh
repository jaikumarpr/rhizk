#!/bin/bash
# Complete release script for rhizk
# Usage: ./scripts/release.sh 0.2.0

set -e

NEW_VERSION=$1

if [ -z "$NEW_VERSION" ]; then
  echo "❌ Error: Version number required"
  echo "Usage: $0 <version>"
  echo "Example: $0 0.2.0"
  exit 1
fi

# Validate version format
if ! [[ $NEW_VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "❌ Error: Invalid version format"
  echo "Version must be in format: MAJOR.MINOR.PATCH (e.g., 0.2.0)"
  exit 1
fi

echo "🚀 Starting release process for version $NEW_VERSION"
echo ""

# Check if on main branch
CURRENT_BRANCH=$(git branch --show-current)
if [ "$CURRENT_BRANCH" != "main" ]; then
  echo "⚠️  Warning: You are not on main branch (current: $CURRENT_BRANCH)"
  read -p "Continue anyway? (y/N) " -n 1 -r
  echo
  if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
  fi
fi

# Check for uncommitted changes
if ! git diff-index --quiet HEAD --; then
  echo "❌ Error: You have uncommitted changes"
  echo "Please commit or stash your changes first"
  exit 1
fi

# Pull latest changes
echo "📥 Pulling latest changes..."
git pull origin main

# Run tests
echo "🧪 Running tests..."
if ! pytest tests/ -v --tb=short; then
  echo "❌ Tests failed! Fix tests before releasing"
  exit 1
fi
echo "✅ All tests passed"
echo ""

# Bump version
echo "🔄 Bumping version to $NEW_VERSION..."
./scripts/bump_version.sh $NEW_VERSION

# Prompt for CHANGELOG update
echo ""
echo "📝 Please update CHANGELOG.md now"
echo "   - Change [Unreleased] to [$NEW_VERSION] - $(date +%Y-%m-%d)"
echo "   - Add release notes for this version"
echo ""
read -p "Press Enter after updating CHANGELOG.md..."

# Show diff
echo ""
echo "📋 Changes to be committed:"
git diff pyproject.toml src/rhizk/__init__.py CHANGELOG.md

# Confirm
echo ""
read -p "Commit and tag version $NEW_VERSION? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
  echo "❌ Release cancelled"
  exit 1
fi

# Commit
echo "💾 Committing changes..."
git add pyproject.toml src/rhizk/__init__.py CHANGELOG.md
git commit -m "chore: release $NEW_VERSION"

# Push to main
echo "📤 Pushing to main..."
git push origin main

# Create and push tag
echo "🏷️  Creating tag v$NEW_VERSION..."
git tag -a v$NEW_VERSION -m "Release $NEW_VERSION"
git push origin v$NEW_VERSION

# Check if gh CLI is available
if command -v gh &> /dev/null; then
  echo ""
  read -p "Create GitHub Release now? (y/N) " -n 1 -r
  echo
  if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🎉 Creating GitHub Release..."
    gh release create v$NEW_VERSION \
      --title "Release $NEW_VERSION" \
      --notes-file CHANGELOG.md \
      --latest
    
    echo ""
    echo "✅ GitHub Release created!"
    echo "   GitHub Actions will automatically publish to PyPI"
    echo ""
    echo "🔗 Monitor progress:"
    echo "   https://github.com/$(git remote get-url origin | sed 's/.*://;s/.git$//')/actions"
  else
    echo ""
    echo "📝 Create GitHub Release manually:"
    echo "   1. Go to: https://github.com/$(git remote get-url origin | sed 's/.*://;s/.git$//')/releases/new"
    echo "   2. Tag: v$NEW_VERSION"
    echo "   3. Title: Release $NEW_VERSION"
    echo "   4. Copy description from CHANGELOG.md"
    echo "   5. Publish release"
  fi
else
  echo ""
  echo "📝 Create GitHub Release:"
  echo "   Option 1: Install GitHub CLI"
  echo "     macOS: brew install gh"
  echo "     Then run: gh release create v$NEW_VERSION --title \"Release $NEW_VERSION\" --notes-file CHANGELOG.md"
  echo ""
  echo "   Option 2: Create manually on GitHub"
  echo "     https://github.com/$(git remote get-url origin | sed 's/.*://;s/.git$//')/releases/new"
fi

echo ""
echo "✨ Release process complete!"
echo ""
echo "📊 Next steps:"
echo "   1. Wait 2-3 minutes for GitHub Actions to complete"
echo "   2. Verify on PyPI: https://pypi.org/project/rhizk/"
echo "   3. Test installation: pip install --upgrade rhizk"
echo "   4. Announce the release!"
echo ""

