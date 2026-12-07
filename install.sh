#!/data/data/com.termux/files/usr/bin/bash
# Hari Jadhav R8 Tool - Termux installer (pkg install r8s2)
set -u

REPO_URL="${R8S2_REPO:-https://rexx-os.github.io/r892/}"
LIST="$PREFIX/etc/apt/sources.list.d/r8s2.list"

say()  { printf '\033[1;36m[r8s2]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m  ok\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m  !!\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m error\033[0m %s\n' "$*" >&2; exit 1; }

say "Hari Jadhav R8 Tool installer"
say "owner: Hari Jadhav | telegram: nullkrishn | instagram: _krishn._02"

command -v pkg >/dev/null 2>&1 || die "ye Termux ke liye hai (pkg nahi mila)"

say "apt repo add kar rahe hain: $REPO_URL"
mkdir -p "$(dirname "$LIST")"
printf 'deb [trusted=yes] %s stable main\n' "$REPO_URL" > "$LIST"
ok "sources.list.d/r8s2.list likh di"

say "pkg update..."
pkg update -y >/dev/null 2>&1 || warn "pkg update me warning aayi, chalne do"

say "pkg install r8s2..."
if pkg install -y r8s2; then
  ok "installed"
  echo
  r8s2 --version && echo
  echo "ab chalao:  r8s2"
else
  warn "install fail hua."
  echo "  check karo: Pages live hai? https://rexx-os.github.io/r892/dists/stable/Release"
  echo "  network: pkg update && pkg install r8s2"
  exit 1
fi
