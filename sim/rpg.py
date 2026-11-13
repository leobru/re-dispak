#!/usr/bin/env python3
"""Копия 2053.bin с генерацией РПГ БЭСМ.

rpg.py ИЗ В

Во всех непустых вариантах конфигурации (логическая зона 0750, раскладка - как в
sim/consuls.py) зажигаются разряды 34 (РПГ) и 36 (обслуживается БЭСМ) слова
ТРАКТЫ - так их ставит ВЫДИНС РПГКЛК по разделу «РПГ БЭСМ». По разряду 36
ГЕНС переписывает ГП1/ГП4 из зоны 0730 на программный МБ, а ГЕНС1 направляет
ПРП 15 на процесс ГП1 (слот '55'). Раздел РПГБ (разряд 2 РАСПП) не ставится:
при нём ГЕНС1.ПОЧП переставляет ГП на ПРП 16, а РПГ-1 в SIMH (перфоратор
ленты pl1) даёт ПРП 15.
"""
import argparse
import struct

ZONE = (8 + 1024) * 8
M48 = (1 << 48) - 1
CONF = (0o750 + 4) * ZONE
TRAKTY = 0o15
E34_E36 = (1 << 33) | (1 << 35)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    args = ap.parse_args()
    data = bytearray(open(args.src, "rb").read())

    def get(i):
        return struct.unpack_from("<Q", data, CONF + 8 * i)[0]

    def put(i, value):
        struct.pack_into("<Q", data, CONF + 8 * i, (get(i) & ~M48) | (value & M48))

    for v in range(16):
        first = 8 + v * 0o40
        if not get(first) & M48:
            continue
        put(first + TRAKTY, (get(first + TRAKTY) & M48) | E34_E36)
    cs = 0
    for i in range(8, 8 + 1024):
        cs += get(i) & M48
        if cs > M48:
            cs = (cs + 1) & M48
    put(3, cs)
    put(7, cs)
    open(args.dst, "wb").write(data)


if __name__ == "__main__":
    main()
