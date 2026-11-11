#!/usr/bin/env python3
"""Words of a module from its БЕМШ listing, compared with a zone image.

  tools/lstwords.py build/lst/uchet.lst ZONE.bin [ORIGIN]

ZONE.bin: 1024 words, 6 bytes each, big-endian (besmtool dump).  ORIGIN is
the octal load address of the listing (default 10000).  Prints every word
that differs and the count of compared words.
"""
import re, sys

def half(f):
    # "rr ooo aaaa" (short address) or "rr oo aaaaa" (long address)
    r, o, a = f.split()
    r = int(r, 8)
    if len(o) == 3:
        return (r << 20) | (int(o, 8) << 12) | int(a, 8)
    return (r << 20) | (1 << 19) | ((int(o, 8) - 0o20) << 15) | int(a, 8)

words = {}
addr = None
pend = None
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    m = re.match(r'^ {20,}([0-7]{5}) +([0-7]{16})\s', line)
    if m:
        words[int(m.group(1), 8)] = int(m.group(2), 8)
        addr = None
        continue
    m = re.match(r'^ {20,}([0-7]{5}) +(\d\d \d{2,3} \d{4,5})\s', line)
    if m:
        addr = int(m.group(1), 8)
        pend = half(m.group(2))
        words[addr] = pend << 24
        continue
    m = re.match(r'^ {25,}(\d\d \d{2,3} \d{4,5})\s', line)
    if m and addr is not None:
        words[addr] = (pend << 24) | half(m.group(1))
        addr = None
        continue

org = int(sys.argv[3], 8) if len(sys.argv) > 3 else 0o10000
d = open(sys.argv[2], 'rb').read()
img = [int.from_bytes(d[i:i + 6], 'big') for i in range(0, len(d), 6)]
bad = 0
for a in sorted(words):
    i = a - org
    if 0 <= i < len(img) and words[a] != img[i]:
        bad += 1
        print('%04o  lst %016o  img %016o' % (i, words[a], img[i]))
print('compared %d words, %d differ' % (len(words), bad))
