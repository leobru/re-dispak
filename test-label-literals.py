#!/usr/bin/env python3
"""Focused checks for BE literal conversion: python3 test-label-literals.py."""

from pathlib import Path
import runpy
import unittest


CONVERT = runpy.run_path(str(Path(__file__).with_name("label-literals.py")))["convert"]


class LiteralConversionTest(unittest.TestCase):
    def test_contents_comments_and_index(self):
        source = ("МОД\tСТАРТ\t0\n\tсч\tA(М1) комментарий B\n"
                  "\tсч\tB\n* A B\nA\tконд\tп' A B ' пояснение\n"
                  "B\tконд\tв'777'в'-1'\n\tФИНИШ\n")
        expected = ("МОД\tСТАРТ\t0\n\tсч\t=п' A B '(М1) комментарий B\n"
                    "\tсч\t=в'777'в'-1'\n* A B\n ЛИТЕР\n"
                    "* пояснение\n\tФИНИШ\n")
        self.assertEqual(CONVERT(source), expected)

    def test_report_selects_one_range(self):
        source = ("\tсч\tA\n\tсч\tB\n\tсч\tD\n\tсч\tC\n"
                  "A\tконд\t1\nB\tконд\t2\nC\tконд\t3\nD\tконд\t4\n")
        result = CONVERT(source, report="A .. B: 2 меток\n  A details\n")
        self.assertIn("\tсч\t=1\n\tсч\t=2\n", result)
        self.assertIn("C\tконд\t3\nD\tконд\t4\n", result)
        self.assertEqual(result.count(" ЛИТЕР\n"), 1)

    def test_outdated_report(self):
        with self.assertRaisesRegex(ValueError, "порядок"):
            CONVERT("\tсч\tB\n\tсч\tA\nA\tконд\t1\nB\tконд\t2\n",
                    report="A .. B: 2 меток\n")

    def test_code_is_unchanged(self):
        source = "\tпб\tA\n\tпб\tB\nA\tсч\t0\nB\tпб\tA\n"
        self.assertEqual(CONVERT(source), source)

    def test_report_with_backward_reference_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "порядок"):
            CONVERT('A\tконд\t1\nB\tконд\t2\n\tсч\tA\n\tсч\tB\n',
                    report='A .. B: 2 меток\n')

    def test_arithmetic_reference_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "сложная ссылка"):
            CONVERT("\tсч\tA+1\n\tсч\tB\nA\tконд\t1\nB\tконд\t2\n")

    def test_exported_label_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "ВХОД"):
            CONVERT("\tсч\tA\n\tсч\tB\nA\tконд\t1\nB\tконд\t2\n\tВХОД\tA\n")

    def test_unlabelled_card_inside_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "другие карты"):
            CONVERT("\tсч\tA\n\tсч\tB\nA\tконд\t1\n\tпам\t1\nB\tконд\t2\n")

    def test_nakopl(self):
        source = Path(__file__).with_name("src").joinpath("nakopl.be").read_text(encoding="utf-8")
        result = CONVERT(source)
        self.assertEqual(result.count(" ЛИТЕР\n"), 1)
        self.assertNotIn("D03450", result)
        self.assertNotIn("D03573", result)
        self.assertIn("\tи\t=п'7'\n", result)
        self.assertIn("\tили\t=п'.00 '\n", result)
        self.assertEqual(CONVERT(result), result)


if __name__ == "__main__":
    unittest.main()
