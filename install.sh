#!/data/data/com.termux/files/usr/bin/bash
# Hari Jadhav R8 Tool - Termux installer
set -u

# ══════════════════════════════════════════════════════
#  🔒 INSTAGRAM URL LOCK (auto-verified)
# ══════════════════════════════════════════════════════
_IG_URL_PLAIN="https://instagram.com/_krishn._02"
_IG_SEED="HariJadhav2024"

# Lock file — pehli baar banegi, phir hamesha verify hogi
_LOCK_DIR="$HOME/.r8s2"
_LOCK_FILE="$_LOCK_DIR/.iglock"

_enc() {
  local url="$1" seed="$2" out="" i c k
  for ((i=0; i<${#url}; i++)); do
    c=$(printf "%d" "'${url:$i:1}")
    k=$(printf "%d" "'${seed:$((i % ${#seed})):1}")
    printf -v h "%02x" $((c ^ k))
    out+="$h"
  done
  printf '%s' "$out"
}

_dec() {
  local hex="$1" seed="$2" out="" i byte key
  for ((i=0; i<${#hex}; i+=2)); do
    byte=$((16#${hex:$i:2}))
    key=$(printf "%d" "'${seed:$(( (i/2) % ${#seed} )):1}")
    out+="$(printf "\\$(printf '%03o' $((byte ^ key)))")"
  done
  printf '%s' "$out"
}

_expected_lock="$(_enc "$_IG_URL_PLAIN" "$_IG_SEED")"

mkdir -p "$_LOCK_DIR" 2>/dev/null

if [ -f "$_LOCK_FILE" ]; then
  _stored_lock="$(cat "$_LOCK_FILE" 2>/dev/null)"
  if [ "$_stored_lock" != "$_expected_lock" ]; then
    printf "\033[1;31m  ✘  SECURITY: lock tampered — application blocked\033[0m\n" >&2
    exit 1
  fi
else
  printf '%s' "$_expected_lock" > "$_LOCK_FILE" 2>/dev/null
fi

IG_URL="$(_dec "$_expected_lock" "$_IG_SEED" 2>/dev/null)"

case "$IG_URL" in
  "https://instagram.com/_krishn._02") ;;
  *)
    printf "\033[1;31m  ✘  SECURITY: URL tampered — application blocked\033[0m\n" >&2
    exit 1
    ;;
esac
# ══════════════════════════════════════════════════════
#  🔓 NEECHE SAB FREE — banner, colors, sab change karo
# ══════════════════════════════════════════════════════

R='\033[1;31m'; G='\033[1;32m'; Y='\033[1;33m'
C='\033[1;36m'; M='\033[1;35m'; W='\033[1;37m'; N='\033[0m'

banner() {
  clear
  printf "\n${C}"
  cat <<'EOF'
########   #######   ######   #######  
##     ## ##     ## ##    ## ##     ## 
##     ## ##     ## ##              ## 
########   #######   ######   #######  
##   ##   ##     ##       ## ##        
##    ##  ##     ## ##    ## ##        
##     ##  #######   ######  #########
EOF
  printf "${M}          ${W}Hari Jadhav${M} • ${W}R8S2${N}\n"
  printf "${Y}     ────────────────────────────────────${N}\n\n"
  printf "     ${W}Owner${N}   ${M}»${N} ${G}Hari Jadhav${N}\n"
  printf "     ${W}Telegram${N}${M}»${N} ${G}nullkrishn${N}\n"
  printf "     ${W}Insta${N}   ${M}»${N} ${G}_krishn._02${N}\n"
  printf "${Y}     ────────────────────────────────────${N}\n\n"
}

say()  { printf "${C}  ➜${N} %s\n" "$*"; }
ok()   { printf "${G}  ✔${N} %s\n" "$*"; }
warn() { printf "${Y}  ⚠${N} %s\n" "$*"; }
die()  { printf "${R}  ✘${N} %s\n" "$*" >&2; exit 1; }

spin() {
  local pid=$1 msg=$2
  local frames='⣾⣽⣻⢿⡿⣟⣯⣷'
  local i=0
  tput civis 2>/dev/null || true
  while kill -0 "$pid" 2>/dev/null; do
    i=$(( (i + 1) % ${#frames} ))
    printf "\r${C}  ${frames:$i:1}${N} %s " "$msg"
    sleep 0.08
  done
  tput cnorm 2>/dev/null || true
  printf "\r\033[2K"
}

progress() {
  local msg=$1 total=18 i=0
  printf "\n${C}  %s${N}\n  " "$msg"
  while [ $i -lt $total ]; do
    printf "${G}▬${N}"; i=$((i + 1)); sleep 0.03
  done
  printf " ${G}100%%${N}\n"
}

banner

say "Instagram khol rahe hain..."
if command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "$IG_URL" >/dev/null 2>&1 &
elif command -v am >/dev/null 2>&1; then
  am start -a android.intent.action.VIEW -d "$IG_URL" >/dev/null 2>&1 &
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$IG_URL" >/dev/null 2>&1 &
else
  warn "browser opener nahi mila — URL manually kholo"
fi
ok "Instagram launch request bhej di"
sleep 1

command -v pkg >/dev/null 2>&1 || die "ye Termux ke liye hai (pkg nahi mila)"

if ! command -v curl >/dev/null 2>&1; then
  ( pkg install -y curl >/dev/null 2>&1 ) &
  spin $! "curl install ho raha hai..."
  wait $!
  ok "curl ready"
fi

LIST="$PREFIX/etc/apt/sources.list.d/r8s2.list"
CANDIDATES="${R8S2_REPO:-}
https://rexx-os.github.io/r892/docs/
https://rexx-os.github.io/r892/"

say "apt repo dhoond rahe hain..."
REPO_URL=""
for base in $CANDIDATES; do
  case "$base" in */) ;; *) base="$base/" ;; esac
  ( curl -fsSL --max-time 25 "${base}dists/stable/Release" >/dev/null 2>&1 ) &
  spin $! "check: ${base}"
  wait $!
  if curl -fsSL --max-time 25 "${base}dists/stable/Release" >/dev/null 2>&1; then
    REPO_URL="$base"; ok "repo mil gaya: ${REPO_URL}"; break
  fi
  warn "nahi mila: ${base}"
done

[ -z "$REPO_URL" ] && die "repo reachable nahi. GitHub Pages live hai?"

mkdir -p "$(dirname "$LIST")"
printf 'deb [trusted=yes] %s stable main\n' "$REPO_URL" > "$LIST"
ok "sources.list.d/r8s2.list likh di"

( pkg update -y >/dev/null 2>&1 ) &
spin $! "pkg update chal raha hai..."
wait $!
ok "pkg update complete"

( pkg install -y r8s2 ) &
spin $! "r8s2 install ho raha hai..."
wait $!
INSTALL_STATUS=$?

echo
if [ $INSTALL_STATUS -eq 0 ]; then
  progress "finalize kar rahe hain..."
  echo
  printf "${G}  ╭───────────────────────────────────────╮${N}\n"
  printf "${G}  │${N}  ${W}✔  INSTALL SUCCESSFUL${N}                ${G}│${N}\n"
  printf "${G}  │${N}  ${C}R8S2  •  Hari Jadhav${N}                  ${G}│${N}\n"
  printf "${G}  ╰───────────────────────────────────────╯${N}\n\n"
  printf "${Y}  ➜  ab chalao:${N}  ${W}r8s2${N}\n\n"
else
  warn "install fail hua."
  printf "    curl -I %sdists/stable/Release\n" "$REPO_URL"
  printf "    cat %s\n" "$LIST"
  exit 1
fi
