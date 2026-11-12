#!/usr/bin/env python3
"""Run with python3 test-label-order.py."""

from pathlib import Path
import runpy
import unittest


ORDER = runpy.run_path(str(Path(__file__).with_name("label-order.py")))


class LabelSelectionTest(unittest.TestCase):
    def test_only_letter_initial_kond_labels(self):
        source = ("\tсч\tA\n\tсч\tБ\n\tсч\tcode\n\tсч\tdata\n"
                  "\tсч\t_1\n\tсч\t.Л\n\tсч\t1Л\n\tсч\t&Л\n"
                  "A\tконд\t1\ncode\tсч\t0\ndata\tпам\t1\n"
                  "_1\tКОНД\t1\n.Л\tКОНД\t1\n1Л\tКОНД\t1\n&Л\tКОНД\t1\n"
                  "Б\tКОНД\t2\n")
        labels = ORDER['read_labels'](source)
        self.assertEqual([label.name for label in labels], ['A', 'Б'])
        self.assertEqual([len(run) for run in ORDER['ordered_ranges'](labels)], [2])
        self.assertEqual([label.first[0] for label in labels], [1, 2])

    def test_repeated_excluded_labels_do_not_fail(self):
        labels = ORDER['read_labels']('&LAB\tэкв\t1\n&LAB\tэкв\t2\n'
                                      'code\tсч\t0\ncode\tпб\t0\n')
        self.assertEqual(labels, [])

    def test_repeated_selected_label_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'повторная метка A'):
            ORDER['read_labels']('A\tконд\t1\nA\tконд\t2\n')

    def test_unused_constant_breaks_range(self):
        labels = ORDER['read_labels']('\tсч\tA\n\tсч\tC\n'
                                      'A\tконд\t1\nB\tконд\t2\nC\tконд\t3\n')
        self.assertEqual([[label.name for label in run]
                          for run in ORDER['ordered_ranges'](labels)], [['A'], ['C']])

    def test_definition_must_follow_first_reference(self):
        source = ('\tсч\tA\n\tсч\tC\nA\tконд\t1\nB\tконд\t2\n'
                  '\tсч\tB\nC\tконд\t3\nD\tконд\tD\n')
        labels = ORDER['read_labels'](source)
        self.assertEqual([[label.name for label in run]
                          for run in ORDER['ordered_ranges'](labels)], [['A'], ['C']])

    def test_later_uses_do_not_disqualify_forward_reference(self):
        labels = ORDER['read_labels']('\tсч\tA\n\tсч\tB\n'
                                      'A\tконд\t1\nB\tконд\t2\n\tсч\tA\n')
        self.assertEqual([[label.name for label in run]
                          for run in ORDER['ordered_ranges'](labels)], [['A', 'B']])


if __name__ == '__main__':
    unittest.main()
