#!/bin/bash
# Starts ten events of each kind on a real dedicated server, loads their places and shows what was placed.
# Usage: TEST_SESSION=<name> tests/server/run.sh <pztest> <OpenSupplies folder> [survivors|planes]
# pztest is a tool that starts and stops a test server; it is not part of this repository.
set -u
if [ $# -eq 2 ]; then
    RESULT=0
    for kind in survivors planes; do "$0" "$@" "$kind" || RESULT=1; done
    exit $RESULT
fi
KIND=$3
PZTEST=$(realpath "$1"); ENGINE=$(realpath "$2"); HERE=$(realpath "$(dirname "$0")"); ROOT=$(realpath "$HERE/../..")
SESSION=${TEST_SESSION:?set it to the name that pztest shows as the user of the server}
STORAGE=$(dirname "$PZTEST")/auto/data/mod_storage/supplies4us
WORK=$(mktemp -d); LOG=$(dirname "$PZTEST")/auto/server.log; IS_OURS=
finish() {
    [ -n "$IS_OURS" ] && { [ -n "${LOG_DIR:-}" ] && mkdir -p "$LOG_DIR" && cp "$LOG" "$LOG_DIR/supplies4us.log"; rm -rf "$STORAGE"; "$PZTEST" stop auto $SESSION > /dev/null; }
    rm -rf "$WORK"
}
trap finish EXIT
fail() { echo "[$KIND] FAIL: $*"; grep -E "\[(Check|OpenSupplies)\]" "$LOG" | tail -30 | cut -c1-250; exit 1; }
wait_for() {
    for _ in $(seq 160); do
        [ "$(grep -cE -- "$1" "$LOG")" -ge "$2" ] && return
        sleep 0.5
    done
    fail "timeout waiting for: $1"
}
mkdir -p "$WORK/classes"
cp -r "$HERE/Supplies4UsCheck" "$WORK/"
echo "return \"$KIND\"" > "$WORK/Supplies4UsCheck/42/media/lua/server/Supplies4UsCheckKind.lua"
javac --release 21 -d "$WORK/classes" "$ENGINE/tests/server/AreaLoader.java" || exit 1
"$PZTEST" start auto $SESSION "$ENGINE/Contents/mods/OpenSupplies" "$ROOT/Contents/mods/Supplies4Us" "$WORK/Supplies4UsCheck" \
    --classpath "$WORK/classes" --main AreaLoader -D area.file="$WORK/area" > "$WORK/start" 2>&1 \
    || { tail -5 "$WORK/start"; echo "FAIL: server not started"; exit 1; }
IS_OURS=1
wait_for "Check\] all started" 1
STARTED=$(grep -cE "OpenSupplies\] Supplies4Us.* started at" "$LOG")
[ "$STARTED" = 30 ] || fail "only $STARTED of 30 events found a place"
# The owner's own list, written while the server runs. One line has a mistake.
printf '\xef\xbb\xbf[LostGroup]\r\n# axes only\r\nBase.Axe = 100, 7-7\r\nBase.NoSuchThing = 100, 1\r\n' > "$STORAGE/loot.txt"
# A side crash needs more room than the others. Steps of 8: every loading area around must be there.
grep -oE "started at [0-9]+,[0-9]+" "$LOG" | tr ',' ' ' | awk '{for (a = -32; a <= 32; a += 32) for (b = -32; b <= 32; b += 32) print $3 + a, $4 + b}' > "$WORK/area.new"
mv "$WORK/area.new" "$WORK/area"
wait_for "Check\] Supplies4Us|Supplies4Us.* (waits|cancelled)" 30
grep -E "Check\] Supplies4Us|OpenSupplies\].*(waits|no room|skipped|failed|trunk|misses|cancelled)" "$LOG" | sed 's/.*> //'
if grep -E "OpenSupplies.*lua:[0-9]+|Supplies4Us.*lua:[0-9]+|attempted" "$LOG" | head -5 | grep .; then fail "errors in the log"; fi
COMPLETE=$(grep -E "Check\] Supplies4Us" "$LOG" | grep -c "complete=true")
echo "[$KIND] complete: $COMPLETE of 30"
EXAMPLE=$STORAGE/loot.example.txt
[ "$(grep -c " = " "$EXAMPLE")" -ge 50 ] || fail "no example of the list of items"
echo "example: $(grep -c "^Base" "$EXAMPLE") items; first: $(grep -m1 "^Base" "$EXAMPLE")"
[ "$COMPLETE" -ge 27 ] || fail "too many incomplete events"
grep -q "loot.txt: skipped line 4, no such item: Base.NoSuchThing" "$LOG" || fail "the mistake in the owner's file was not logged"
[ "$KIND" = planes ] && { echo "[planes] PASS"; exit 0; }
AXES=$(grep -E "Check\] Supplies4Us.LostGroup" "$LOG" | grep -cE "axes=([7-9]|1[0-9])")
echo "groups with the owner's items: $AXES of 10"
[ "$AXES" = 10 ] || fail "the owner's file was not used"
echo "[$KIND] PASS"
