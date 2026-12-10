"""Singly linked FIFO queue for pending bank transfers."""


class Node:
    """A transfer node."""

    def __init__(self, ma_lenh, tai_khoan_nhan, so_tien):
        self.ma_lenh = ma_lenh
        self.tai_khoan_nhan = tai_khoan_nhan
        self.so_tien = so_tien
        self.next = None


class TransferLine:
    """FIFO singly linked queue with constant-time enqueue and dequeue."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def __len__(self):
        return self.size

    def add_last(self, node):
        """Append one node in O(1), without traversing or using a list."""
        if not isinstance(node, Node):
            raise TypeError("node must be a Node.")
        if node.next is not None:
            raise ValueError("node must not already link to another node.")
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
        return node

    def remove_first(self):
        """Remove and return the first node in O(1)."""
        if self.head is None:
            return None
        removed = self.head
        self.head = removed.next
        removed.next = None
        self.size -= 1
        if self.head is None:
            self.tail = None
        return removed

    def __iter__(self):
        current = self.head
        while current is not None:
            yield current
            current = current.next


def money(amount):
    """Format an integer amount using Vietnamese thousands separators."""
    return f"{amount:,}".replace(",", ".") + "đ"


def make_line():
    """Create the four transfers shown in the assignment example."""
    line = TransferLine()
    samples = (
        ("LC0001", "1500201234567", 2_500_000),
        ("LC0002", "3100205551234", 15_000_000),
        ("LC0003", "1500209876543", 750_000),
        ("LC0004", "5400201112223", 120_000_000),
    )
    for ma_lenh, tai_khoan_nhan, so_tien in samples:
        line.add_last(Node(ma_lenh, tai_khoan_nhan, so_tien))
    return line
