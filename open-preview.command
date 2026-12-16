#!/usr/bin/env bash
# macOS: double-click to open Remotion Studio for the most recent project.
cd "$(dirname "$0")"
P=$(ls -d projects/2*/ 2>/dev/null | sort | tail -1)
[ -n "$P" ] || { echo "No projects yet. Run: tools/scripts/new-project.sh <topic-slug>"; read -r; exit 1; }
exec bash tools/scripts/preview.sh "$(basename "$P")"
