#!/usr/bin/env python3
"""Read BEMSH objects and compare code and relocation records, not timestamps."""

from collections import Counter
from pathlib import Path


CYRILLIC = "ЮАБЦДЕФГХИЙКЛМНОПЯРСТУЖВЬЫЗШЭЩЧ"
LOOKALIKES = str.maketrans("ABEKMHOPCTYX", "АВЕКМНОРСТУХ")
WORD_BYTES = 6
ZONE_WORDS = 1024


def decode_name(word):
    result = []
    for byte in word.to_bytes(WORD_BYTES, "big"):
        if 0o100 <= byte <= 0o137:
            byte -= 0o40
        elif 0o240 <= byte <= 0o337:
            byte -= 0o140
        result.append(CYRILLIC[byte - 96] if 96 <= byte < 127 else chr(byte))
    return "".join(result).translate(LOOKALIKES)


class BemshObject:
    def __init__(self, path):
        self.path = Path(path)
        data = self.path.read_bytes()
        if not data or len(data) % (ZONE_WORDS * WORD_BYTES):
            raise ValueError(f"{path}: expected complete 6144-byte zones")
        self.words = [int.from_bytes(data[i:i + WORD_BYTES], "big")
                      for i in range(0, len(data), WORD_BYTES)]
        self.position = self.chunk_count = 0
        header = self.read_chunk()
        self.name = decode_name(header[1]).rstrip()
        self.origin = header[2] & 0o77777
        self.min_reloc = header[3] & 0o77777
        self.max_reloc = header[4] & 0o77777
        self.length = header[6] & 0o77777
        if not self.length or self.origin + self.length > 0o100000:
            raise ValueError(f"{path}: invalid address range")
        self.halves = {}
        self.entries = {}
        self.externs = [None]  # External references are numbered from one.
        for _ in range(header[5] & 0o77777):
            self.read_code_chunk(self.read_chunk())
        for i in range(header[7] & 0o77777):
            if i % 6 == 0:
                chunk = self.read_chunk()
            name = decode_name(chunk[i % 6 * 2]).rstrip()
            if name in self.entries:
                raise ValueError(f"{path}: duplicate entry {name}")
            self.entries[name] = chunk[i % 6 * 2 + 1]
        for i in range(header[8] & 0o77777):
            if i % 6 == 0:
                chunk = self.read_chunk()
            module = decode_name(chunk[i % 6 * 2])
            name = decode_name(chunk[i % 6 * 2 + 1])
            self.externs.append((module.rstrip(" \0"), name.rstrip(" \0"),
                                 module.endswith("\0")))
        for half in self.halves.values():
            for _, kind, value in half[3]:
                if kind == "E" and not 0 < value < len(self.externs):
                    raise ValueError(f"{path}: invalid external reference {value:o}")

    def read_chunk(self):
        end = self.position + 12
        if end > len(self.words):
            raise ValueError(f"{self.path}: truncated object record")
        chunk = self.words[self.position:end]
        self.position = end
        self.chunk_count += 1
        if self.chunk_count % 85 == 0:
            # 85 twelve-word records and four padding words fill a zone.
            # Do not read the padding into chunk[0]: it is still needed.
            self.position += 4
            if self.position > len(self.words):
                raise ValueError(f"{self.path}: missing zone padding")
        return chunk

    def read_code_chunk(self, chunk):
        address = 2 * (((chunk[10] & 0o177) << 8) | (chunk[11] & 0o377))
        continuation = False
        for i in range(20):
            command = (chunk[i // 2] >> (24 if i % 2 == 0 else 0)) & 0xffffff
            more = (chunk[10] >> (47 - i)) & 1
            absolute = (chunk[10] >> (27 - i)) & 1
            long_address = (chunk[11] >> (47 - i)) & 1
            external = (chunk[11] >> (27 - i)) & 1
            if not continuation:
                if address % 2 == 0 and not command and not more and long_address and external:
                    break  # The remaining storage is reserved (BSS).
                if not 2 * self.origin <= address < 2 * (self.origin + self.length):
                    raise ValueError(f"{self.path}: code outside module at {address // 2:05o}")
                if address in self.halves:
                    raise ValueError(f"{self.path}: overlapping code records")
                self.halves[address] = [command, absolute, long_address, []]
            else:
                operation = chr((command >> 16) - 0o40)
                if operation not in "+-":
                    raise ValueError(f"{self.path}: unsupported relocation operator {operation!r}")
                kind = "E" if external else "A" if absolute else "R"
                self.halves[address][3].append((operation, kind, command & 0o77777))
            continuation = bool(more)
            if not continuation:
                address += 1
        if continuation:
            raise ValueError(f"{self.path}: unfinished relocation expression")

    def canonical_half(self, address):
        if address not in self.halves:
            return None  # Keep reserved storage distinct from explicit zeroes.
        command, absolute, long_address, terms = self.halves[address]
        terms = tuple((op, kind, self.externs[value] if kind == "E" else value)
                      for op, kind, value in terms)
        # Address width cannot affect an absolute halfword without relocation.
        width = long_address if not absolute or terms else None
        return command, absolute, width, terms


def compare_objects(original, rebuilt):
    """Return differences; metadata timestamps and record packing are ignored."""
    differences = []
    for field in ("name", "origin", "length", "min_reloc", "max_reloc", "entries"):
        if getattr(original, field) != getattr(rebuilt, field):
            differences.append(f"{field}: {getattr(original, field)!r} != {getattr(rebuilt, field)!r}")
    if Counter(original.externs[1:]) != Counter(rebuilt.externs[1:]):
        differences.append("external symbol tables differ")
    for address in sorted(original.halves.keys() | rebuilt.halves.keys()):
        left = original.canonical_half(address)
        right = rebuilt.canonical_half(address)
        if left != right:
            differences.append(f"{address // 2:05o}.{address % 2}: {left!r} != {right!r}")
    return differences


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("rebuilt")
    args = parser.parse_args()
    try:
        original = BemshObject(args.original)
        rebuilt = BemshObject(args.rebuilt)
        differences = compare_objects(original, rebuilt)
        for difference in differences:
            print(difference)
        if not differences:
            print(f"{original.name}: matched {original.length} words, relocations, entries and externals")
        sys.exit(bool(differences))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
