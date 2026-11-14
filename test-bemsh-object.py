#!/usr/bin/env python3
"""Object-reader regressions, including the disassembler's zone-boundary bug."""

import copy
from pathlib import Path
import tempfile
import unittest

from bemsh_object import BemshObject, compare_objects


class ObjectTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "module.bin"
        # Header plus 84 code records: the last code record ends at the
        # zone boundary and must survive reading the four padding words.
        header = [0] * 12
        header[5], header[6] = 84, 840
        words = header[:]
        for record in range(84):
            command = record + 1
            address = record * 10
            words.extend([(command << 24) | command] * 10)
            words.extend([(((1 << 20) - 1) << 8) | (address >> 8), address & 255])
        words.extend([0] * 4)
        self.path.write_bytes(b"".join(word.to_bytes(6, "big") for word in words))
        self.original = BemshObject(self.path)

    def test_last_record_survives_zone_padding(self):
        self.assertEqual(len(self.original.halves), 1680)
        self.assertEqual(self.original.halves[1660][0], 84)
        self.assertEqual(self.original.halves[1679][0], 84)

    def test_rejects_incomplete_zone(self):
        self.path.write_bytes(self.path.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "complete"):
            BemshObject(self.path)

    def test_detects_code_change(self):
        changed = copy.deepcopy(self.original)
        changed.halves[1660][0] ^= 1
        self.assertTrue(compare_objects(self.original, changed))

    def test_detects_relocation_change_with_same_code(self):
        changed = copy.deepcopy(self.original)
        changed.halves[1660][1] = 0
        self.assertTrue(compare_objects(self.original, changed))

    def test_detects_entry_change(self):
        changed = copy.deepcopy(self.original)
        changed.entries["ВХОД"] = 10
        self.assertTrue(compare_objects(self.original, changed))

    def test_detects_external_table_change(self):
        changed = copy.deepcopy(self.original)
        changed.externs.append(("ИТОГ", "РЯ", False))
        self.assertTrue(compare_objects(self.original, changed))

    def test_detects_reserved_storage_change(self):
        changed = copy.deepcopy(self.original)
        del changed.halves[1660]
        self.assertTrue(compare_objects(self.original, changed))

    def test_ignores_width_of_absolute_halfword(self):
        changed = copy.deepcopy(self.original)
        changed.halves[1660][2] ^= 1
        self.assertFalse(compare_objects(self.original, changed))


if __name__ == "__main__":
    unittest.main()
