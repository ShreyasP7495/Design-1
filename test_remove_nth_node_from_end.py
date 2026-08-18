import unittest

from remove_nth_node_from_end import (
    Solution,
    build_linked_list,
    to_list,
)


class RemoveNthFromEndTest(unittest.TestCase):
    def setUp(self):
        self.solution = Solution()

    def remove(self, values, n):
        head = build_linked_list(values)
        return to_list(self.solution.removeNthFromEnd(head, n))

    def test_removes_node_from_middle(self):
        self.assertEqual(self.remove([1, 2, 3, 4, 5], 2), [1, 2, 3, 5])

    def test_removes_last_node(self):
        self.assertEqual(self.remove([1, 2, 3, 4, 5], 1), [1, 2, 3, 4])

    def test_removes_head_when_n_equals_length(self):
        self.assertEqual(self.remove([1, 2, 3, 4, 5], 5), [2, 3, 4, 5])

    def test_single_node_list_becomes_empty(self):
        self.assertEqual(self.remove([1], 1), [])

    def test_two_node_list_removing_head(self):
        self.assertEqual(self.remove([1, 2], 2), [2])

    def test_two_node_list_removing_tail(self):
        self.assertEqual(self.remove([1, 2], 1), [1])

    def test_empty_list_returns_none(self):
        self.assertIsNone(self.solution.removeNthFromEnd(None, 1))

    def test_n_larger_than_length_leaves_list_unchanged(self):
        self.assertEqual(self.remove([1, 2, 3], 4), [1, 2, 3])

    def test_non_positive_n_leaves_list_unchanged(self):
        self.assertEqual(self.remove([1, 2, 3], 0), [1, 2, 3])
        self.assertEqual(self.remove([1, 2, 3], -1), [1, 2, 3])

    def test_duplicate_values_removes_only_target_position(self):
        self.assertEqual(self.remove([7, 7, 7, 7], 3), [7, 7, 7])

    def test_remaining_list_is_properly_terminated(self):
        head = build_linked_list([1, 2, 3])
        new_head = self.solution.removeNthFromEnd(head, 1)
        self.assertEqual(new_head.val, 1)
        self.assertEqual(new_head.next.val, 2)
        self.assertIsNone(new_head.next.next)

    def test_longer_list_removes_expected_position(self):
        values = list(range(1, 101))
        expected = [v for v in values if v != 91]
        self.assertEqual(self.remove(values, 10), expected)


if __name__ == "__main__":
    unittest.main()
