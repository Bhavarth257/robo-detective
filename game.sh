#!/usr/bin/env bash
# Robo Detective - level manager
#   ./game.sh list                 show levels + your progress
#   ./game.sh start <NN>           show the mission briefing for a level
#   ./game.sh check <NN>           auto-grade your fix (headless, isolated)
#   ./game.sh hint <NN> [1|2|3]    progressive hints (1 = gentle, 3 = strong)
#   ./game.sh solution <NN>        reveal the full answer + explanation
#   ./game.sh reset <NN>           restore a level to its original broken state
#   ./game.sh run <NN>             build a level and launch it with Gazebo + RViz windows
#   ./game.sh setup                build the simulation core (needed once for levels 07+)
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME="$ROOT/.game"
CONF="$GAME/levels.conf"
PROGRESS="$GAME/progress"
GRADER_DOMAIN="${DOJO_GRADER_DOMAIN:-87}"
CORE="$ROOT/core_ws"

B=$'\e[1m'; G=$'\e[32m'; R=$'\e[31m'; Y=$'\e[33m'; C=$'\e[36m'; N=$'\e[0m'

die() { echo "${R}$*${N}" >&2; exit 1; }

lookup() {  # sets DIR PKG LAUNCH TITLE SIM for level $1
  local line
  line=$(grep -E "^$1\|" "$CONF") || die "Unknown level '$1'. Try: ./game.sh list"
  IFS='|' read -r _ DIR PKG LAUNCH TITLE SIM <<<"$line"
}

ensure_core() {  # build the Gazebo simulation core once
  if [[ ! -f "$CORE/install/setup.bash" ]]; then
    echo "  building the simulation core (one time)..."
    (cd "$CORE" && colcon build --symlink-install >/dev/null 2>&1) || die "core build failed: cd $CORE && colcon build"
  fi
}

cmd_setup() {
  (cd "$CORE" && colcon build --symlink-install) || die "core build failed"
  echo "${G}Simulation core ready.${N} In every new terminal for levels 07+, run:"
  echo "    source $CORE/install/setup.bash"
}

cmd_run() {
  lookup "$1"
  local ldir="$ROOT/levels/$DIR"
  set +u
  if [[ "$SIM" == gz ]]; then ensure_core; source "$CORE/install/setup.bash"; fi
  (cd "$ldir" && colcon build --symlink-install) || die "build failed"
  source "$ldir/install/setup.bash"
  set -u
  echo "${B}Launching level $1: ros2 launch $PKG $LAUNCH${N}  (Ctrl+C to stop)"
  ros2 launch "$PKG" "$LAUNCH"
}

norm() { printf '%02d' "$((10#$1))"; }

cmd_list() {
  echo "${B}Robo Detective${N}"
  echo
  local tier=""
  while IFS='|' read -r num dir pkg launch title sim; do
    [[ -z "$num" || "$num" == \#* ]] && continue
    case "$num" in
      01) t="Tier 1 - communication basics (turtlesim)" ;;
      07) t="Tier 2 - Gazebo, bridge & TF (Gazebo Fortress)" ;;
      13) t="Tier 3 - SLAM" ;;
      19) t="Tier 4 - Nav2" ;;
      *) t="$tier" ;;
    esac
    [[ "$t" != "$tier" ]] && { tier="$t"; echo "  ${B}$tier${N}"; }
    if grep -qx "$num" "$PROGRESS" 2>/dev/null; then mark="${G}[x]${N}"; else mark="[ ]"; fi
    printf '  %s  Level %s  %-28s %s\n' "$mark" "$num" "$title" "${C}levels/$dir${N}"
  done <"$CONF"
  echo
  echo "Levels 07+ need the simulation core: ./game.sh setup (once), then"
  echo "source ~/robo-detective/core_ws/install/setup.bash in each new terminal."
}

cmd_start() {
  lookup "$1"
  echo
  cat "$ROOT/levels/$DIR/README.md"
  echo
}

cmd_check() {
  lookup "$1"
  local lvl="$1" ldir="${LEVEL_DIR_OVERRIDE:-$ROOT/levels/$DIR}"
  local gdir="$ldir/.grader" logs="$ldir/.grader/logs"
  local underlay="/opt/ros/humble/setup.bash" args=""
  mkdir -p "$logs"
  echo "${B}Grading level $lvl: $TITLE${N}"
  if [[ "$SIM" == gz ]]; then
    ensure_core
    underlay="$CORE/install/setup.bash"
    args="gui:=false rviz:=false"
  fi

  echo "  [1/3] building (isolated build in .grader/, your build/ is untouched)..."
  if ! (set +u; source "$underlay"; cd "$ldir" && colcon --log-base "$gdir/log" build \
          --build-base "$gdir/build" --install-base "$gdir/install" \
          >"$logs/build.log" 2>&1); then
    tail -n 25 "$logs/build.log"
    echo "${R}FAIL: build failed${N} (full log: $logs/build.log)"
    return 1
  fi

  echo "  [2/3] launching '$PKG $LAUNCH' headless on ROS_DOMAIN_ID=$GRADER_DOMAIN..."
  local pidfile="$gdir/launch.pid"
  rm -f "$pidfile"
  (
    set +u
    # shellcheck disable=SC1091
    source "$gdir/install/setup.bash"
    export ROS_DOMAIN_ID=$GRADER_DOMAIN ROS_LOCALHOST_ONLY=1 QT_QPA_PLATFORM=offscreen
    export IGN_PARTITION="dojo_grader_$$"
    # shellcheck disable=SC2086
    exec setsid bash -c 'echo $$ > "$0"; exec ros2 launch "$1" "$2" ${@:3}' \
      "$pidfile" "$PKG" "$LAUNCH" $args
  ) >"$logs/launch.log" 2>&1 &
  for _ in $(seq 50); do [[ -s "$pidfile" ]] && break; sleep 0.1; done
  local lpid; lpid=$(cat "$pidfile" 2>/dev/null)

  echo "  [3/3] watching the robot..."
  local rc
  (
    export ROS_DOMAIN_ID=$GRADER_DOMAIN ROS_LOCALHOST_ONLY=1
    python3 "$GAME/checker.py" "$lvl"
  )
  rc=$?

  cp "$logs/launch.log" "$logs/launch_at_verdict.log" 2>/dev/null
  if [[ -n "$lpid" ]]; then
    kill -INT "$lpid" 2>/dev/null
    for _ in $(seq 16); do kill -0 "$lpid" 2>/dev/null || break; sleep 0.5; done
    kill -KILL -- "-$lpid" 2>/dev/null
  fi
  wait 2>/dev/null

  if [[ $rc -eq 0 ]]; then
    grep -qx "$lvl" "$PROGRESS" 2>/dev/null || echo "$lvl" >>"$PROGRESS"
    echo
    echo "${G}${B}Level $lvl cleared!${N} Run ./game.sh solution $lvl to compare with the reference fix."
  else
    echo
    echo "${Y}Last lines of the launch output (full log: $logs/launch.log):${N}"
    tail -n 12 "$logs/launch_at_verdict.log" | sed 's/^/    /'
    echo
    echo "${R}Not fixed yet.${N} Stuck? ./game.sh hint $lvl 1"
  fi
  return $rc
}

section() {  # print section $2 of the encoded hint file for level $1
  local f="$GAME/hints/$1.b64"
  [[ -f "$f" ]] || die "No hints for level $1"
  base64 -d "$f" | awk -v want="$2" '
    /^@@/ { on = ($0 == "@@" want); next }
    on { print }'
}

cmd_hint() {
  lookup "$1"
  local n="${2:-1}"
  [[ "$n" =~ ^[123]$ ]] || die "Hint number must be 1, 2 or 3"
  echo "${Y}${B}Level $1 - hint $n/3${N}"
  section "$1" "HINT$n"
  [[ "$n" -lt 3 ]] && echo && echo "(More: ./game.sh hint $1 $((n + 1)))"
}

cmd_solution() {
  lookup "$1"
  if ! grep -qx "$1" "$PROGRESS" 2>/dev/null; then
    read -r -p "You have not cleared level $1 yet. Reveal the solution anyway? [y/N] " a
    [[ "$a" =~ ^[Yy]$ ]] || exit 0
  fi
  echo "${G}${B}Level $1 - solution${N}"
  section "$1" "SOLUTION"
}

cmd_reset() {
  lookup "$1"
  read -r -p "Reset level $1? This deletes your edits and builds in levels/$DIR. [y/N] " a
  [[ "$a" =~ ^[Yy]$ ]] || exit 0
  rm -rf "$ROOT/levels/$DIR"
  tar -xzf "$GAME/pristine/$1.tar.gz" -C "$ROOT/levels"
  echo "Level $1 restored to its broken state."
}

[[ $# -ge 1 ]] || { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0; }
action="$1"; shift
case "$action" in
  list|status) cmd_list ;;
  start)    [[ $# -ge 1 ]] || die "usage: ./game.sh start <NN>"; cmd_start "$(norm "$1")" ;;
  check)    [[ $# -ge 1 ]] || die "usage: ./game.sh check <NN>"; cmd_check "$(norm "$1")" ;;
  hint)     [[ $# -ge 1 ]] || die "usage: ./game.sh hint <NN> [n]"; cmd_hint "$(norm "$1")" "${2:-1}" ;;
  solution) [[ $# -ge 1 ]] || die "usage: ./game.sh solution <NN>"; cmd_solution "$(norm "$1")" ;;
  reset)    [[ $# -ge 1 ]] || die "usage: ./game.sh reset <NN>"; cmd_reset "$(norm "$1")" ;;
  run)      [[ $# -ge 1 ]] || die "usage: ./game.sh run <NN>"; cmd_run "$(norm "$1")" ;;
  setup)    cmd_setup ;;
  *) die "Unknown command '$action'" ;;
esac
