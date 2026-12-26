import unittest

from inventory import add_item, remove_item, total_value


class InventoryTests(unittest.TestCase):
    def test_add_accumulates_in_place(self):
        stock = {}
        self.assertIs(add_item(stock, 'apple', 2), stock)
        self.assertIs(add_item(stock, 'apple', 3), stock)
        self.assertEqual(stock, {'apple': 5})
        with self.assertRaises(ValueError):
            add_item(stock, 'apple', -1)
        self.assertEqual(stock, {'apple': 5})

    def test_remove_updates_and_deletes(self):
        stock = {'apple': 5}
        self.assertIs(remove_item(stock, 'apple', 2), stock)
        self.assertEqual(stock, {'apple': 3})
        with self.assertRaises(KeyError):
            remove_item(stock, 'pear', 1)
        with self.assertRaises(ValueError):
            remove_item(stock, 'apple', 4)
        self.assertEqual(stock, {'apple': 3})
        self.assertIs(remove_item(stock, 'apple', 3), stock)
        self.assertEqual(stock, {})

    def test_total_ignores_missing_prices(self):
        self.assertEqual(total_value({'apple': 3, 'pear': 5}, {'apple': 1.5}), 4.5)
        self.assertEqual(total_value({'pear': 5}, {}), 0.0)
        self.assertIsInstance(total_value({}, {}), float)
        self.assertIsInstance(total_value({'apple': 3}, {'apple': 2}), float)


if __name__ == '__main__':
    unittest.main()
