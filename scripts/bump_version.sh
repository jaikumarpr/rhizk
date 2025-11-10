#!/bin/bash
# Bump version script for rhizk
# Usage: ./scripts/bump_version.sh 0.2.0

set -e

NEW_VERSION=$1

if [ -z "$NEW_VERSION" ]; then
  echo "❌ Error: Version number required"
  echo "Usage: $0 <version>"
  echo "Example: $0 0.2.0"
  exit 1
fi

# Validate version format (basic check)
if ! [[ $NEW_VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "❌ Error: Invalid version format"
  echo "Version must be in format: MAJOR.MINOR.PATCH (e.g., 0.2.0)"
  exit 1
fi

echo "🔄 Bumping version to $NEW_VERSION..."

# Update pyproject.toml
if [[ "$OSTYPE" == "darwin"* ]]; then
  # macOS
  sed -i '' "s/version = \".*\"/version = \"$NEW_VERSION\"/" pyproject.toml
else
  # Linux
  sed -i "s/version = \".*\"/version = \"$NEW_VERSION\"/" pyproject.toml
fi

# Update __init__.py
if [[ "$OSTYPE" == "darwin"* ]]; then
  # macOS
  sed -i '' "s/__version__ = \".*\"/__version__ = \"$NEW_VERSION\"/" src/rhizk/__init__.py
else
  # Linux
  sed -i "s/__version__ = \".*\"/__version__ = \"$NEW_VERSION\"/" src/rhizk/__init__.py
fi

echo "✅ Version bumped to $NEW_VERSION in:"
echo "   - pyproject.toml"
echo "   - src/rhizk/__init__.py"
echo ""
echo "📝 Next steps:"
echo "   1. Update CHANGELOG.md:"
echo "      - Change [Unreleased] to [$NEW_VERSION] - $(date +%Y-%m-%d)"
echo "      - Add release notes"
echo ""
echo "   2. Commit changes:"
echo "      git add pyproject.toml src/rhizk/__init__.py CHANGELOG.md"
echo "      git commit -m \"chore: release $NEW_VERSION\""
echo ""
echo "   3. Push to GitHub:"
echo "      git push origin main"
echo ""
echo "   4. Create and push tag:"
echo "      git tag -a v$NEW_VERSION -m \"Release $NEW_VERSION\""
echo "      git push origin v$NEW_VERSION"
echo ""
echo "   5. Create GitHub Release (triggers PyPI publish):"
echo "      gh release create v$NEW_VERSION --title \"Release $NEW_VERSION\" --notes-file CHANGELOG.md"
echo ""
echo "🚀 Or use: ./scripts/release.sh $NEW_VERSION"
