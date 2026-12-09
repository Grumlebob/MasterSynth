#!/usr/bin/env bash
# Publish every reworked song after confirming nobody else changed its package since the backup.
cd "C:/Users/jgrum/Documents/Programming/synth" || exit 1
B="C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/pre-figures/Songs"
PY="Chart Prep/.venv/Scripts/python.exe"
for id in "$@"; do
  out=$("$PY" -B -X utf8 -c "
import sys; sys.path.insert(0, 'Chart Prep')
import build_dance as bd
from pathlib import Path
print(Path(bd.manifest_track('$id')['output']).name)")
  if [ -f "Songs/$out" ] && [ -f "$B/$out" ] && ! cmp -s "Songs/$out" "$B/$out"; then
    echo "SKIP $id: Songs/$out changed since the backup"; continue
  fi
  if "$PY" -B -X utf8 "Chart Prep/build_dance.py" "$id" --publish > "C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/publish-$id.log" 2>&1; then
    echo "published $id -> $(tail -1 "C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/publish-$id.log")"
  else
    echo "FAILED $id: $(grep -E 'gate|FAIL|PROBLEM|Error' "C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/publish-$id.log" | head -3)"
  fi
done
