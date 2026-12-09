#!/bin/bash
cd "C:/Users/jgrum/Documents/Programming/synth/Chart Prep"
for id in zrFI2gJSuwA mHodVJy4eXQ 6xoB4ZiKKn0 E2oArmXzPfo q604eed4ad0 pPw_izFr5PA HBr8N-MyU_w DkWqeSZYl1c tK1k3IYmlUE vHbnvS3Dxk8 vLim2Uxn5DM 6IePXKswTmU; do
  .venv/Scripts/python.exe -B -X utf8 recraft.py "$id" || echo "$id: recraft exited with $?"
done
echo ALL DONE
