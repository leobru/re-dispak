#!/bin/sh
# АЦПУ ЕС-7032/7033 (А0ЕС ДА, А1ЕС ДА): задача печатается через увв '70'/'71'
# (ПЕЧАТЬ, МЕТОД не 0; в SIMH - set prnN es). Образ с разрядами 25/24 ТРАКТЫ
# делает sim/esprn.py.
#   sim/esprn.sh [0|1|both|onl] [задача]
#     0    - А0ЕС, печать на АЦПУ 0 (по умолчанию)
#     1    - А1ЕС, печать на АЦПУ 1 (ONL A1); АЦПУ 0 - АЦПУ-128
#     both - А0ЕС и А1ЕС, печать на АЦПУ 1
#     onl  - в конфигурации АЦПУ ЕС нет; оператор включает его запросом
#            ONL ЕС1 (ТР6 = 10, ТР5 = 13: 24 р. ПРЕДЕЛ, ЦИРКУЛ), печать на АЦПУ 1
# Печатает ### ESPRN OK / ### ESPRN FAILED; распечатка - sim/run/output.txt.
here=$(cd "$(dirname "$0")" && pwd)
mode=${1:-0}
dir=$here/esprn.tmp
rm -rf "$dir"; mkdir -p "$dir"
case $mode in
0)  units=0
    prn='set prn0 es\nattach -n prn0 output.txt' ;;
1)  units=1
    prn='attach -n prn0 prn0.txt\nset prn1 es\nattach -n prn1 output.txt' ;;
both) units=01
    prn='set prn0 es\nattach -n prn0 prn0.txt\nset prn1 es\nattach -n prn1 output.txt' ;;
onl) units=
    prn='attach -n prn0 prn0.txt\nset prn1 es\nattach -n prn1 output.txt' ;;
*)  echo "usage: $0 [0|1|both|onl] [job]"; exit 2 ;;
esac
if [ $mode = onl ]; then
    cp "$here/../build/2053.bin" "$dir/2053.bin"
else
    "$here/esprn.py" "$here/../build/2053.bin" "$dir/2053.bin" $units || exit 1
fi
sed "s|^attach -n prn0 output.txt\$|$prn|" "$here/boot.ini" > "$dir/boot.ini"
# ONL A1 вместо ONL A0: ТР5 = 4.
[ $mode = 0 ] || sed -i 's|^d 5 1$|d 5 4|' "$dir/boot.ini"
# ONL ЕС1 перед ONL A1; между запросами пауза (ВЗУ ЗАПРОС гасит частые).
[ $mode != onl ] || sed -i 's|^; Включение АЦПУ (ONL A0).$|d 6 10\nd 5 13\nset cpu req\nexpect -r "ECT.*\\n"\ngo\nstep 200000000\n|' "$dir/boot.ini"
IMAGE=$dir/2053.bin TIMEOUT=${TIMEOUT:-60} "$here/run.sh" "${2:-$here/prime.job}" "$dir/boot.ini" > /dev/null 2>&1
rc=$?
case $mode in 0) n=0 ;; *) n=1 ;; esac
rm -rf "$dir"
# run.sh ждёт строку из пятёрок в конце распечатки; до неё - строка "*АЦПУ-N".
if [ $rc = 0 ] && tr -d '\r' < "$here/run/output.txt" | grep -aq "АЦПУ-$n"; then
    echo "### ESPRN OK"; exit 0
fi
echo "### ESPRN FAILED"; exit 1
