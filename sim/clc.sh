#!/bin/sh
# Графопостроитель CalComp (устройство CLC в SIMH): задача sim/jobs/e1205.job
# выдаёт слово с сумматора экстракодом Э50 '1205' (М3 = '71717').
#   sim/clc.sh          - CLC подключён: задача кончается, слово в sim/run/clc.txt
#   sim/clc.sh off      - CLC не подключён: ОС ждёт, выдавая «ВК.Г» (включи ГП)
#   JOB=sim/jobs/e1211.job sim/clc.sh - массив из 64 слов через Э50 '1211' (КОБГР)
#   JOB=sim/jobs/e7600.job sim/clc.sh - Э50 '7600': движения пера по таймеру
#       (МОТТ ГРАФУ, увв '152'; в clc.txt строки "152 ...")
#   JOB=sim/jobs/e7600u.job sim/clc.sh - Э50 '7600' со словом 0 = 0 (УПРИН):
#       одно движение кодом из слова 1
# ПРП 8 -> РОДОН -> АВХОД (ТРУБКА) -> МОТТ втрубу -> ТРУБКА БУДИЛ -> рег '35'.
# Печатает ### CLC OK / ### CLC FAILED (или ### ВК.Г для off).
here=$(cd "$(dirname "$0")" && pwd)
dir=$here/clc.tmp
rm -rf "$dir"; mkdir -p "$dir"
if [ "$1" = off ]; then
    cp "$here/boot.ini" "$dir/boot.ini"
else
    sed 's|^attach -n prn0 output.txt$|attach -n prn0 output.txt\nattach -n clc clc.txt|' \
        "$here/boot.ini" > "$dir/boot.ini"
fi
TIMEOUT=${TIMEOUT:-60} "$here/run.sh" "${JOB:-$here/jobs/e1205.job}" "$dir/boot.ini" > /dev/null 2>&1
rm -rf "$dir"
cd "$here/run"
if [ "$1" = off ]; then
    if tr -d '\r' < log.txt | grep -aq 'BK.Г'; then echo "### ВК.Г"; exit 0; fi
    echo "### CLC FAILED"; exit 1
fi
cat clc.txt 2>/dev/null
if [ -s clc.txt ] && tr -d '\r' < output.txt | grep -aq 'КОНЕЦ ЗАДАЧИ'; then
    echo "### CLC OK"; exit 0
fi
echo "### CLC FAILED"; exit 1
