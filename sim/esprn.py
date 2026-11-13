#!/usr/bin/env python3
"""Копия 2053.bin с АЦПУ ЕС-7032/7033 по каналу 0 (раздел А0ЕС ДА).

esprn.py ИЗ В

Во всех непустых вариантах конфигурации (логическая зона 0750) зажигается
разряд 25 слова ТРАКТЫ; из него ПЕЧАТЬ берёт режим АЦПУ 0 (МЕТОД).
В SIMH - set prn0 es.
"""
import struct
import sys

ZONE = (8 + 1024) * 8
M48 = (1 << 48) - 1
CONF = (0o750 + 4) * ZONE
TRAKTY = 0o15
E25 = 1 << 24


def main():
    src, dst = sys.argv[1:3]
    data = bytearray(open(src, "rb").read())

    def get(i):
        return struct.unpack_from("<Q", data, CONF + 8 * i)[0]

    def put(i, value):
        struct.pack_into("<Q", data, CONF + 8 * i, (get(i) & ~M48) | (value & M48))

    for v in range(16):
        first = 8 + v * 0o40
        if get(first) & M48:
            put(first + TRAKTY, get(first + TRAKTY) | E25)
    cs = 0
    for i in range(8, 8 + 1024):
        cs += get(i) & M48
        if cs > M48:
            cs = (cs + 1) & M48
    put(3, cs)
    put(7, cs)
    open(dst, "wb").write(data)


if __name__ == "__main__":
    main()
