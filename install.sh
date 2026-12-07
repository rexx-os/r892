#!/data/data/com.termux/files/usr/bin/bash
# Hari Jadhav R8 Tool - Termux installer (pkg install r8s2)
set -u

say()  { printf '\033[1;36m[r8s2]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m  ok\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m  !!  \033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m error\033[0m %s\n' "$*" >&2; exit 1; }

say "Hari Jadhav R8 Tool installer"
say "owner: Hari Jadhav | telegram: nullkrishn | instagram: _krishn._02"

command -v pkg >/dev/null 2>&1 || die "ye Termux ke liye hai (pkg nahi mila)"
command -v curl >/dev/null 2>&1 || pkg install -y curl >/dev/null 2>&1

LIST="$PREFIX/etc/apt/sources.list.d/r8s2.list"

# Pages kabhi /docs se serve hota hai, kabhi root se - dono try karo
CANDIDATES="${R8S2_REPO:-}
https://rexx-os.github.io/r892/docs/
https://rexx-os.github.io/r892/"

say "apt repo dhoond rahe hain..."
REPO_URL=""
for base in $CANDIDATES; do
  case "$base" in */) ;; *) base="$base/" ;; esac
  if curl -fsSL --max-time 25 "${base}dists/stable/Release" >/dev/null 2>&1; then
    REPO_URL="$base"; break
  fi
  warn "nahi mila: ${base}dists/stable/Release"
done

if [ -z "$REPO_URL" ]; then
  die "repo reachable nahi. GitHub Pages live hai? (Settings > Pages, branch main, folder /docs)"
fi
ok "repo: $REPO_URL"

mkdir -p "$(dirname "$LIST")"
printf 'deb [trusted=yes] %s stable main\n' "$REPO_URL" > "$LIST"
ok "sources.list.d/r8s2.list likh di"

say "pkg update..."
pkg update -y >/dev/null 2>&1 || warn "pkg update me warning aayi, aage badh rahe hain"

say "pkg install r8s2..."
if pkg install -y r8s2; then
  ok "installed"
  echo
  r8s2 --version 2>/dev/null || true
  echo
  echo "ab chalao:  r8s2"
else
  warn "install fail hua."
  echo "  debug:"
  echo "    curl -I ${REPO_URL}dists/stable/Release"
  echo "    cat $LIST"
  echo "    pkg update"
  exit 1
fi
