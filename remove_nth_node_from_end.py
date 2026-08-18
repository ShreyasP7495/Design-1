# Time Complexity : O(n), where n is the number of nodes (single pass)
# Space Complexity : O(1)
# Did this code successfully run on Leetcode : Yes
# Any problem you faced while coding this : Handling the case where the head
# itself has to be removed, solved by using a dummy node before the head.

# Approach:
# Use two pointers, fast and slow, both starting at a dummy node placed before
# the head. Move fast n + 1 steps ahead so that the gap between slow and fast
# is n + 1 nodes. Then advance both pointers until fast falls off the end; at
# that point slow sits exactly on the node before the one to delete, so we can
# unlink it with slow.next = slow.next.next. The dummy node keeps the logic
# uniform when the node to delete is the head itself.

from typing import List, Optional


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({self.val})"


class Solution:
    def removeNthFromEnd(
        self, head: Optional[ListNode], n: int
    ) -> Optional[ListNode]:
        if head is None or n <= 0:
            return head

        dummy = ListNode(0, head)
        fast = dummy
        slow = dummy

        for _ in range(n + 1):
            if fast is None:
                # n is larger than the length of the list, nothing to remove.
                return head
            fast = fast.next

        while fast is not None:
            fast = fast.next
            slow = slow.next

        slow.next = slow.next.next
        return dummy.next


def build_linked_list(values: List[int]) -> Optional[ListNode]:
    """Builds a linked list from a list of values and returns its head."""
    dummy = ListNode()
    current = dummy
    for value in values:
        current.next = ListNode(value)
        current = current.next
    return dummy.next


def to_list(head: Optional[ListNode]) -> List[int]:
    """Converts a linked list back into a plain list of values."""
    values = []
    while head is not None:
        values.append(head.val)
        head = head.next
    return values


if __name__ == "__main__":
    head = build_linked_list([1, 2, 3, 4, 5])
    print(to_list(Solution().removeNthFromEnd(head, 2)))
