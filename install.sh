#!/usr/bin/env sh
# Copy the skills into a flat skills directory (default: ~/.claude/skills).
# Shared scripts/ and reference/ go inside the tbilisi-property-research folder.
set -e
DEST="${1:-$HOME/.claude/skills}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
for d in "$HERE"/skills/*/; do
  name="$(basename "$d")"
  mkdir -p "$DEST/$name"
  cp "$d/SKILL.md" "$DEST/$name/SKILL.md"
done
rm -rf "$DEST/tbilisi-property-research/scripts" "$DEST/tbilisi-property-research/reference"
cp -r "$HERE/scripts" "$HERE/reference" "$DEST/tbilisi-property-research/"
echo "installed $(ls "$HERE/skills" | wc -l) skills into $DEST"
