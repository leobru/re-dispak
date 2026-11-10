#!/bin/sh
# Ошибка обмена при откачке листа в БОЭК1 (ФОРКУС/ПЧ/ОШЗП).
#   sim/boekerr.sh [повтор|лист]   - по умолчанию повтор
# Обычная задача (sim/run.sh). После загрузки, при первом возврате из ФИЗУР в
# ФОРКУС (БОЭК1, 15272), сумматор обнуляется: ФИЗУР «вернул ошибку». По
# R.Е18 = 0 управление идёт на ОШЗП.
#   повтор - ОЧЕНЬ ∧ ЕБУФЛ ≠ 0: ПБ ПЧ, повтор обмена;
#   лист   - на 15300, перед И ЕБУФЛ, сумматор обнуляется ещё раз (лист
#            пользователя): ПО (М17), ошибка записи пропускается.
# Трассируются 40 команд после ОШЗП (sim/run/log.txt). Ожидается, что задача
# кончится (### JOB DONE). В варианте К-71 здесь были ПБ номлин и ПО избоэ7
# в МОТТ, и ОС вставала на СТ175 в ДИСП70.
# Адреса - по build/lst/boek1.lst; при сдвиге БОЭК1 их надо обновить.
here=$(cd "$(dirname "$0")" && pwd)
dir=$here/boekerr.tmp
rm -rf "$dir"; mkdir -p "$dir"
acc=
[ "$1" = лист ] && acc='d ACC 0;'
echo "break 15300;echo ### ОШЗП;nobreak 15300;${acc}set cpu debug;step 40;set cpu nodebug;continue" > "$dir/arm.sim"
sed "s|^echo ### BOOTED\$|echo ### BOOTED\nbreak 15272;echo ### INJECT;d ACC 0;nobreak 15272;do $dir/arm.sim;continue|" \
    "$here/boot.ini" > "$dir/boot.ini"
TIMEOUT=${TIMEOUT:-60} "$here/run.sh" "" "$dir/boot.ini" > /dev/null 2>&1
rc=$?
grep -a '^### ' "$here/run/log.txt" | sort -u
grep -a -E '^[0-7]{5} [LR]:' "$here/run/log.txt" | grep -q '^00175' && echo "### СТ175"
rm -rf "$dir"
grep -aq '^### JOB DONE' "$here/run/log.txt" || { echo "### BOEKERR FAILED"; exit 1; }
exit $rc
