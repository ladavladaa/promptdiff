'''Tests for promptdiff.diff.'''
import unittest

from promptdiff.diff import (
    Change,
    is_constraint,
    line_changes,
    normalize,
    removed_constraints,
    summarize,
)


class NormalizeTests(unittest.TestCase):
    def test_collapses_case_and_spacing(self):
        self.assertEqual(normalize('  MUST   Keep   This. '), 'must keep this')

    def test_removes_trailing_punctuation(self):
        self.assertEqual(normalize('Avoid duplicates!!!'), 'avoid duplicates')


class ConstraintTests(unittest.TestCase):
    def test_detects_must(self):
        self.assertTrue(is_constraint('You must include a retry key.'))

    def test_detects_negative_phrase(self):
        self.assertTrue(is_constraint('Do not send secrets in the payload.'))

    def test_plain_sentence_is_not_constraint(self):
        self.assertFalse(is_constraint('The payload contains an order id.'))


class LineChangeTests(unittest.TestCase):
    def test_added_line(self):
        changes = line_changes(['a'], ['a', 'b'])
        self.assertEqual(changes, [Change('added', None, 'b', 'line added')])

    def test_removed_constraint(self):
        changes = line_changes(['You must retry.'], [])
        self.assertEqual(changes[0].kind, 'removed')
        self.assertEqual(changes[0].note, 'constraint removed')

    def test_changed_constraint(self):
        changes = line_changes(['You must retry.'], ['You should retry.'])
        self.assertEqual(changes[0].kind, 'changed')
        self.assertEqual(changes[0].note, 'constraint wording changed')

    def test_summary_counts(self):
        changes = [
            Change('added', None, 'x'),
            Change('removed', 'y', None),
            Change('changed', 'a', 'b'),
        ]
        self.assertEqual(summarize(changes), {'added': 1, 'removed': 1, 'changed': 1})


class RemovedConstraintTests(unittest.TestCase):
    def test_reports_missing_constraint(self):
        old = ['You must retry.', 'Keep responses small.']
        new = ['Keep responses small.']
        self.assertEqual(removed_constraints(old, new), ['You must retry.'])

    def test_ignores_normalized_match(self):
        old = ['You must retry.']
        new = ['  you   must retry ']
        self.assertEqual(removed_constraints(old, new), [])


if __name__ == '__main__':
    unittest.main()
