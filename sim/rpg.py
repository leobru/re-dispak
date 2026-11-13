#!/usr/bin/env python3
"""Копия 2053.bin с генерацией РПГ БЭСМ.

rpg.py [--bits 34,36] ИЗ В

Во всех непустых вариантах конфигурации (логическая зона 0750, раскладка - как в
sim/consuls.py) зажигаются разряды 34 (РПГ) и 36 (обслуживается БЭСМ) слова
ТРАКТЫ - так их ставит ВЫДИНС РПГКЛК по разделу «РПГ БЭСМ». По разряду 36
ГЕНС переписывает ГП1/ГП4 из зоны 0730 на программный МБ, а ГЕНС1 направляет
ПРП 15 на процесс ГП1 (слот '55'). Раздел РПГБ (разряд 2 РАСПП) не ставится:
при нём ГЕНС1.ПОЧП переставляет ГП на ПРП 16, а РПГ-1 в SIMH (перфоратор
ленты pl1) даёт ПРП 15.

--bits задаёт другой набор разрядов ТРАКТЫ (по умолчанию 34,36). Например,
34,35,37 - РПГ на другой машине и «CALCOMP БЭСМ»: работа 6 РОБОТа (ГП)
тогда отказывается от потока в поле 3 очереди, и его берёт работа 5 - слот
'3', БЕНСОН. Без Е34 поток берёт работа 6 и будит незагруженный ГП1.
"""
import argparse
import struct

ZONE = (8 + 1024) * 8
M48 = (1 << 48) - 1
CONF = (0o750 + 4) * ZONE
TRAKTY = 0o15


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bits", default="34,36")
    ap.add_argument("src")
    ap.add_argument("dst")
    args = ap.parse_args()
    bits = 0
    for b in args.bits.split(","):
        bits |= 1 << (int(b) - 1)
    data = bytearray(open(args.src, "rb").read())

    def get(i):
        return struct.unpack_from("<Q", data, CONF + 8 * i)[0]

    def put(i, value):
        struct.pack_into("<Q", data, CONF + 8 * i, (get(i) & ~M48) | (value & M48))

    for v in range(16):
        first = 8 + v * 0o40
        if not get(first) & M48:
            continue
        put(first + TRAKTY, (get(first + TRAKTY) & M48) | bits)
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
