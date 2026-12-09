#!/bin/bash
cd "C:/Users/jgrum/Documents/Programming/synth/Chart Prep"
for id in zrFI2gJSuwA mHodVJy4eXQ 6xoB4ZiKKn0 E2oArmXzPfo q604eed4ad0 pPw_izFr5PA HBr8N-MyU_w DkWqeSZYl1c tK1k3IYmlUE vHbnvS3Dxk8 vLim2Uxn5DM 6IePXKswTmU zOVkU-P3SyA; do
  echo "=== $id"
  .venv/Scripts/python.exe -B -X utf8 build_dance.py "$id" --publish 2>&1 | grep -E "FAIL|PROBLEM|Published|published|Wrote|wrote|Error|error|Traceback|waived|ok strong" | head -20
  echo "exit ${PIPESTATUS[0]}"
done
echo ALL DONE
