# vim:ts=4 sw=4 expandtab softtabstop=4
import unittest

import jsonschema

import jsonmerge


class TestVersionLimit(unittest.TestCase):
    """Regression tests for the version strategy's limit option.

    The limit has to apply to an existing history as well as to a freshly
    appended entry, and a limit of zero allows no entries at all, which is
    what get_schema() advertises as maxItems.
    """

    def test_version_limit_zero_drops_new_value(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 0}}

        self.assertEqual(jsonmerge.merge(None, "a", schema), [])

    def test_version_limit_zero_drops_existing_history(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 0}}

        base = [{'value': "a"}, {'value': "b"}]

        self.assertEqual(jsonmerge.merge(base, "c", schema), [])

    def test_version_limit_zero_keeps_duplicate_history_empty(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 0}}

        base = [{'value': "a"}]

        self.assertEqual(jsonmerge.merge(base, "a", schema), [])

    def test_version_limit_zero_merge_validates(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 0}}

        merger = jsonmerge.Merger(schema)
        self.assertEqual(merger.get_schema()['maxItems'], 0)

        base = merger.merge(None, "a")
        jsonschema.validate(base, merger.get_schema())

    def test_version_limit_trims_history_on_duplicate(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 1}}

        base = [{'value': "old"}, {'value': "same"}]

        self.assertEqual(jsonmerge.merge(base, "same", schema),
                         [{'value': "same"}])

    def test_version_limit_trims_history_on_duplicate_longer_base(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 2}}

        base = [{'value': "one"}, {'value': "two"}, {'value': "same"}]

        self.assertEqual(jsonmerge.merge(base, "same", schema),
                         [{'value': "two"}, {'value': "same"}])

    def test_version_limit_trims_history_without_duplicates(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 2}}

        base = [{'value': "one"}, {'value': "two"}]

        self.assertEqual(jsonmerge.merge(base, "three", schema),
                         [{'value': "two"}, {'value': "three"}])

    def test_version_limit_keeps_history_below_limit(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 5}}

        base = [{'value': "one"}, {'value': "two"}]

        self.assertEqual(jsonmerge.merge(base, "three", schema),
                         [{'value': "one"}, {'value': "two"},
                          {'value': "three"}])

    def test_version_no_limit_keeps_full_history(self):

        schema = {'mergeStrategy': 'version'}

        base = [{'value': "one"}, {'value': "same"}]

        self.assertEqual(jsonmerge.merge(base, "same", schema),
                         [{'value': "one"}, {'value': "same"}])

    def test_version_limit_zero_with_ignore_dups_disabled(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 0, 'ignoreDups': False}}

        base = [{'value': "a"}]

        self.assertEqual(jsonmerge.merge(base, "a", schema), [])

    def test_version_limit_one_with_ignore_dups_disabled(self):

        schema = {'mergeStrategy': 'version',
                  'mergeOptions': {'limit': 1, 'ignoreDups': False}}

        base = [{'value': "a"}]

        self.assertEqual(jsonmerge.merge(base, "a", schema),
                         [{'value': "a"}])


if __name__ == '__main__':
    unittest.main()
