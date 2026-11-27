# Helpers for the practical run.sh scripts: each command is printed as "$ command"
# followed by its real output, so the transcript can go straight into the manual.
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$LAB/work"
OUT="$LAB/outputs"
export NO_COLOR=1 GIT_PAGER=cat PAGER=cat TERM=dumb
export DOCKER_CLI_HINTS=false BUILDKIT_PROGRESS=plain

# run 'command'        -> prints "$ command" then the output
run() {
  printf '$ %s\n' "$*"
  local out
  out=$(eval "$@" 2>&1 | sed -e 's/\x1b\[[0-9;]*[A-Za-z]//g' -e 's/\r$//')
  [ -n "$out" ] && printf '%s\n' "$out"
  echo
}

# note 'text'          -> a comment line in the transcript
note() { printf '# %s\n' "$*"; }

# capture NAME         -> send everything that follows to outputs/NAME.txt (and the screen)
capture() { exec > >(tee "$OUT/$1.txt") 2>&1; }
