#!/bin/bash
cd "C:/Users/jgrum/Documents/Programming/synth/Chart Prep"
for id in zrFI2gJSuwA mHodVJy4eXQ E2oArmXzPfo q604eed4ad0 pPw_izFr5PA DkWqeSZYl1c; do
  .venv/Scripts/python.exe -B -X utf8 recraft.py "$id" || echo "$id: recraft exited with $?"
done
echo ALL DONE
