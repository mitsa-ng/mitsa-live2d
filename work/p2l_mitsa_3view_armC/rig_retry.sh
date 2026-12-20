#!/bin/sh
# ./rig_retry.sh <out_name>: run.sh with a watchdog. PSD2Live's dlopen of libp2l_runtime.dylib sometimes hangs
# forever in the system code-signature check; a fresh JVM usually gets through.
W="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:?out dir name}"
for try in 1 2 3 4 5; do
  rm -rf "$W/$OUT"
  "$W/run.sh" "$OUT" > "$W/run_$OUT.log" 2>&1 & pid=$!
  i=0; while kill -0 $pid 2>/dev/null; do
    sleep 10; i=$((i+10))
    # stuck: no MCP endpoint printed after 150 s
    if [ $i -ge 150 ] && ! grep -q endpoint "$W/$OUT/_mcp_stdout.log" 2>/dev/null; then
      echo "try $try: PSD2Live start-up hung, retrying"; pkill -f "$W/$OUT/_mcp_store"; pkill -f "run_p2l.py run-p2l .*$W/$OUT"; break
    fi
  done
  wait $pid; rc=$?
  [ $rc -eq 0 ] && { echo "try $try ok"; exit 0; }
  grep -q endpoint "$W/$OUT/_mcp_stdout.log" 2>/dev/null && { echo "try $try failed after start-up (rc=$rc), see run_$OUT.log"; exit $rc; }
  sleep 15
done
exit 1
