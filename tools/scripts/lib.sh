# Shared helpers for tools/scripts/*.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# Load .env without overriding variables already set (non-empty) in the shell.
if [ -f "$ROOT/.env" ]; then
  while IFS='=' read -r k v; do
    [[ "$k" =~ ^[A-Z0-9_]+$ ]] || continue
    v="${v%\"}"; v="${v#\"}"
    [ -n "${!k:-}" ] || export "$k=$v"
  done < "$ROOT/.env"
fi
say() { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
ok() { printf '  \033[32mOK\033[0m   %s\n' "$*"; }
bad() { printf '  \033[31mMISS\033[0m %s\n' "$*"; }
die() { printf '\033[31mError:\033[0m %s\n' "$*" >&2; exit 1; }
# Resolve a project argument: full path, folder name, or slug suffix.
resolve_project() {
  local a="${1:-}"; [ -n "$a" ] || die "project required"
  if [ -d "$a" ] && [ -f "$a/PROJECT.md" ]; then (cd "$a" && pwd); return; fi
  if [ -d "$ROOT/projects/$a" ]; then echo "$ROOT/projects/$a"; return; fi
  local m; m=$(ls -d "$ROOT"/projects/2*_"$a" 2>/dev/null | tail -1 || true)
  [ -n "$m" ] || die "project not found: $a"; echo "$m"
}
# Next version number for files matching prefix in dir: prints vNN
next_version() {
  local dir="$1" prefix="$2" n=0 f v
  for f in "$dir"/"$prefix"_v[0-9][0-9]*; do
    [ -e "$f" ] || continue
    v=$(basename "$f" | sed -E "s/^.*_v([0-9]+)\..*$/\1/"); v=$((10#$v)); [ "$v" -gt "$n" ] && n=$v
  done
  printf 'v%02d' $((n+1))
}
