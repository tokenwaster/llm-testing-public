import unittest
from inventory import add_item, remove_item, total_value


class InventoryTests(unittest.TestCase):
    def test_add(self):
        stock = {}
        self.assertIs(add_item(stock, 'a', 2), stock)
        add_item(stock, 'a', 3)
        self.assertRaises(ValueError, add_item, stock, 'a', -1)
        self.assertEqual(stock, {'a': 5})

    def test_remove(self):
        stock = {'a': 3}
        self.assertRaises(KeyError, remove_item, stock, 'b', 1)
        self.assertRaises(ValueError, remove_item, stock, 'a', 4)
        self.assertIs(remove_item(stock, 'a', 1), stock)
        self.assertEqual(stock, {'a': 2})
        self.assertEqual(remove_item(stock, 'a', 2), {})

    def test_value(self):
        self.assertEqual(total_value({'a': 2, 'b': 3, 'c': 4}, {'a': 1.5, 'c': 2}), 11.0)
        self.assertEqual(total_value({}, {}), 0.0)
        self.assertIsInstance(total_value({'a': 2}, {}), float)


if __name__ == '__main__':
    unittest.main()
