#!/usr/bin/env bash
# Open Remotion Studio (live preview, timeline, scrubbing) for a project.
# Usage: tools/scripts/preview.sh <project>
. "$(dirname "$0")/lib.sh"
P="$(resolve_project "${1:-}")"
cd "$P/04-edit-project" && exec npx remotion studio src/index.ts
