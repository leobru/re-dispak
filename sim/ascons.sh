#!/bin/sh
# АС и КОНСУЛЫ одновременно, ТМГУ НЕТ: операторский терминал на АС (tty11 =
# физ. 013, консоль SIMH) даёт приглашение T013(01) и отвечает на ВРЕ, затем
# сеанс по telnet на КОНСУЛЕ T031 (tty25) по sim/term.scr. Образ правят
# sim/muxvt.py (АС) и sim/consuls.py (КОНСУЛЫ как видеотоны VIDI).
#   sim/ascons.sh            - прогон, TIMEOUT секунд на всё (по умолчанию 100)
# Печатает ### BOOTED / ### PROMPT / ### ВРЕ OK / ### SESSION T031 OK или FAILED.
here=$(cd "$(dirname "$0")" && pwd)
ini=$here/ascons.ini
freeport() {
    python3 -c 'import socket; s = socket.socket(); s.bind(("", 0)); print(s.getsockname()[1])'
}
port25=$(freeport) port26=$(freeport)
. "$here/setup.sh"
"$here/muxvt.py" 2053.bin 2053.bin 13
"$here/consuls.py" 2053.bin 2053.bin
PORT25=$port25 PORT26=$port26 "$besm6" boot.ini < /dev/null > sim.out 2>&1 &
pid=$!
deadline=$(( $(date +%s) + ${TIMEOUT:-100} ))
stop() {
    kill $pid 2>/dev/null
    wait $pid 2>/dev/null
}
until grep -aq '^### ВРЕ OK' sim.out 2>/dev/null; do
    if ! kill -0 $pid 2>/dev/null || [ "$(date +%s)" -ge "$deadline" ]; then
        stop
        grep -a '^### ' sim.out
        tail -c 600 sim.out; echo
        echo "### AS FAILED"
        exit 1
    fi
    sleep 1
done
grep -a '^### ' sim.out
left=$(( deadline - $(date +%s) ))
if LINE=031 timeout $left "$here/tty.py" $port25 "$here/term.scr" > session031.txt; then
    echo "### SESSION T031 OK"
    rc=0
else
    cat session031.txt
    echo "### SESSION T031 FAILED"
    rc=1
fi
stop
exit $rc
