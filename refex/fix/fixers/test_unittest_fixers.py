# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Tests for refex.fix.fixers.unittest_fixers."""

from absl.testing import absltest
from absl.testing import parameterized

from refex import search
from refex.fix import fixer
from refex.fix.fixers import unittest_fixers


def _rewrite(fixer_, code):
  return search.rewrite_string(fixer_, code, 'example_test.py')


class UnittestFixersTest(parameterized.TestCase):
  fixers = fixer.CombiningPythonFixer(unittest_fixers.SIMPLE_PYTHON_FIXERS)

  @parameterized.named_parameters(
      (
          'deprecated_assert_items_equal',
          'self.assertItemsEqual(a, b)',
          'self.assertCountEqual(a, b)',
      ),
      ('true_eq', 'self.assertTrue(a == b)', 'self.assertEqual(a, b)'),
      ('true_ne', 'self.assertTrue(a != b)', 'self.assertNotEqual(a, b)'),
      ('true_is', 'self.assertTrue(a is b)', 'self.assertIs(a, b)'),
      ('true_is_not', 'self.assertTrue(a is not b)', 'self.assertIsNot(a, b)'),
      ('false_is', 'self.assertFalse(a is b)', 'self.assertIsNot(a, b)'),
      ('false_is_not', 'self.assertFalse(a is not b)', 'self.assertIs(a, b)'),
      ('true_in', 'self.assertTrue(a in b)', 'self.assertIn(a, b)'),
      ('true_not_in', 'self.assertTrue(a not in b)', 'self.assertNotIn(a, b)'),
      ('false_in', 'self.assertFalse(a in b)', 'self.assertNotIn(a, b)'),
      ('false_not_in', 'self.assertFalse(a not in b)', 'self.assertIn(a, b)'),
      ('true_gt', 'self.assertTrue(a > b)', 'self.assertGreater(a, b)'),
      ('true_ge', 'self.assertTrue(a >= b)', 'self.assertGreaterEqual(a, b)'),
      ('true_lt', 'self.assertTrue(a < b)', 'self.assertLess(a, b)'),
      ('true_le', 'self.assertTrue(a <= b)', 'self.assertLessEqual(a, b)'),
      (
          'true_isinstance',
          'self.assertTrue(isinstance(a, b))',
          'self.assertIsInstance(a, b)',
      ),
      (
          'true_not_isinstance',
          'self.assertTrue(not isinstance(a, b))',
          'self.assertNotIsInstance(a, b)',
      ),
      (
          'false_isinstance',
          'self.assertFalse(isinstance(a, b))',
          'self.assertNotIsInstance(a, b)',
      ),
      (
          'false_not_isinstance',
          'self.assertFalse(not isinstance(a, b))',
          'self.assertIsInstance(a, b)',
      ),
      ('assert_len_zero', 'self.assertLen(x, 0)', 'self.assertEmpty(x)'),
  )
  def test_rewrites_assertion(self, before, after):
    self.assertEqual(after, _rewrite(self.fixers, before))

  @parameterized.named_parameters(
      ('false_eq', 'self.assertFalse(a == b)'),
      ('false_ne', 'self.assertFalse(a != b)'),
      ('assert_len_nonzero', 'self.assertLen(x, 1)'),
  )
  def test_preserves_excluded_assertions(self, code):
    self.assertEqual(code, _rewrite(self.fixers, code))

  @parameterized.named_parameters(
      ('true_eq', 'self.assertTrue(a == b)'),
      ('true_ne', 'self.assertTrue(a != b)'),
  )
  def test_no_duplicate_fixer_matches(self, code):
    """Equality fixers are registered once (no duplicate findings)."""
    matches = [
        f
        for f in unittest_fixers.SIMPLE_PYTHON_FIXERS
        if list(
            search.find_iter(
                fixer.CombiningPythonFixer([f]), code, 'example_test.py'
            )
        )
    ]
    self.assertLen(matches, 1)


if __name__ == '__main__':
  absltest.main()
