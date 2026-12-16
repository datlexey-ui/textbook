#!/usr/bin/env bash
# Create a new isolated video project from projects/_template.
# Usage: tools/scripts/new-project.sh <topic-slug> [--format 9x16|16x9|1x1] [--title "Title"] [--date YYYY-MM-DD] [--no-install]
. "$(dirname "$0")/lib.sh"
SLUG="${1:-}"; [ -n "$SLUG" ] || die "usage: new-project.sh <topic-slug> [--format 9x16|16x9|1x1] [--title T] [--date D]"; shift
FORMAT="9x16"; DATE="$(date +%F)"; TITLE=""; INSTALL=1
while [ $# -gt 0 ]; do case "$1" in
  --format) FORMAT="$2"; shift;; --title) TITLE="$2"; shift;; --date) DATE="$2"; shift;; --no-install) INSTALL=0;;
  *) die "unknown option $1";; esac; shift; done
[[ "$SLUG" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || die "slug must be English lowercase kebab-case (a-z, 0-9, '-'): got '$SLUG'"
[[ "$FORMAT" =~ ^(9x16|16x9|1x1)$ ]] || die "format must be 9x16, 16x9 or 1x1"
[[ "$DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || die "date must be YYYY-MM-DD"
[ -n "$TITLE" ] || TITLE="$(echo "$SLUG" | tr '-' ' ')"
NAME="${DATE}_${SLUG}"; DEST="$ROOT/projects/$NAME"
[ -e "$DEST" ] && die "project already exists: projects/$NAME"

cp -R "$ROOT/projects/_template" "$DEST"
esc() { printf '%s' "$1" | sed -e 's/[\/&|]/\\&/g'; }
grep -rlI --exclude-dir=node_modules -e '__SLUG__' -e '__TITLE__' -e '__DATE__' -e '__FORMAT__' "$DEST" | while read -r f; do
  sed -i.bak -e "s|__SLUG__|$(esc "$SLUG")|g" -e "s|__TITLE__|$(esc "$TITLE")|g" -e "s|__DATE__|$DATE|g" -e "s|__FORMAT__|$FORMAT|g" "$f" && rm -f "$f.bak"
done
ok "created projects/$NAME ($FORMAT)"
if [ "$INSTALL" -eq 1 ]; then
  say "linking workspace (npm install)"
  (cd "$ROOT" && npm install --no-fund --no-audit >/dev/null) && ok "dependencies ready"
fi
echo "Next: fill projects/$NAME/PROJECT.md, then follow AGENTS.md pipeline."
echo "Preview: tools/scripts/preview.sh $NAME"
