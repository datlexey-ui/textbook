#!/usr/bin/env bash
# Copy an owner-approved draft into final-videos/. Run ONLY after explicit approval.
# Usage: tools/scripts/approve.sh <project> <draft-file-name-or-path>
. "$(dirname "$0")/lib.sh"
P="$(resolve_project "${1:-}")"; F="${2:-}"; [ -n "$F" ] || die "draft file required"
[ -f "$F" ] || F="$P/05-draft-videos/$(basename "$F")"
[ -f "$F" ] || die "draft not found: $2"
case "$(basename "$F")" in *_test_v*|*_smoke_v*) die "test/smoke renders cannot be approved";; esac
DEST="$ROOT/final-videos/$(basename "$F")"
[ -e "$DEST" ] && die "already in final-videos: $(basename "$F")"
cp "$F" "$DEST"
printf -- '- [x] Approved %s on %s\n' "$(basename "$F")" "$(date +%F)" >> "$P/PROJECT.md"
ok "final-videos/$(basename "$F")"
