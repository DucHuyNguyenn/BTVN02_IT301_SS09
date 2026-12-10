import unittest

from lenh_cho import Node, TransferLine, make_line, money


class TransferLineTests(unittest.TestCase):
    def test_sample_and_money_format(self):
        line = make_line()

        self.assertEqual(len(line), 4)
        self.assertEqual(line.head.ma_lenh, "LC0001")
        self.assertEqual(line.tail.ma_lenh, "LC0004")
        self.assertEqual(money(138_250_000), "138.250.000đ")

    def test_remove_all_then_add_again(self):
        line = make_line()
        for expected_id in ("LC0001", "LC0002", "LC0003", "LC0004"):
            self.assertEqual(line.remove_first().ma_lenh, expected_id)

        self.assertEqual(line.size, 0)
        self.assertIsNone(line.head)
        self.assertIsNone(line.tail)

        new_node = Node("LC0005", "1500207778889", 5_000_000)
        line.add_last(new_node)
        self.assertIs(line.head, new_node)
        self.assertIs(line.tail, new_node)
        self.assertEqual(line.remove_first(), new_node)
        self.assertIsNone(line.tail)

    def test_empty_remove_is_safe(self):
        line = TransferLine()

        self.assertIsNone(line.remove_first())
        self.assertEqual(line.size, 0)


if __name__ == "__main__":
    unittest.main()
