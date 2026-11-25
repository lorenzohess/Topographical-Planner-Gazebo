#!/bin/bash
# Print the hash of a git tree object of the working tree (code, docs, specs, map metadata; not results/).
# It makes no commit and moves no branch. Compare two snapshots with: git diff --stat A B; git diff A B
set -e
cd "$(dirname "$0")/.."
IDX=$(mktemp)
cp .git/index "$IDX"
GIT_INDEX_FILE="$IDX" git add -A -- src vendor sweeps docs maps review old CLAUDE.md README.md .gitignore .gitattributes
GIT_INDEX_FILE="$IDX" git write-tree
rm -f "$IDX"
