#!/bin/sh
# АЦПУ ЕС-7032/7033 по каналу 0 (А0ЕС ДА): задача sim/prime.job печатается
# через увв '70' (ПЕЧАТЬ, МЕТОД не 0; в SIMH - set prn0 es).
# Образ с разрядом 25 ТРАКТЫ делает sim/esprn.py.
#   sim/esprn.sh [задача]
# Печатает ### ESPRN OK / ### ESPRN FAILED; распечатка - sim/run/output.txt.
here=$(cd "$(dirname "$0")" && pwd)
dir=$here/esprn.tmp
rm -rf "$dir"; mkdir -p "$dir"
"$here/esprn.py" "$here/../build/2053.bin" "$dir/2053.bin" || exit 1
sed 's|^attach -n prn0 output.txt$|set prn0 es\nattach -n prn0 output.txt|' \
    "$here/boot.ini" > "$dir/boot.ini"
IMAGE=$dir/2053.bin TIMEOUT=${TIMEOUT:-60} "$here/run.sh" "${1:-$here/prime.job}" "$dir/boot.ini" > /dev/null 2>&1
rc=$?
rm -rf "$dir"
# run.sh ждёт строку из пятёрок в конце распечатки; до неё - строка "*АЦПУ-0".
if [ $rc = 0 ] && tr -d '\r' < "$here/run/output.txt" | grep -aq 'АЦПУ-0'; then
    echo "### ESPRN OK"; exit 0
fi
echo "### ESPRN FAILED"; exit 1
