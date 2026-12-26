import unittest

from inventory import add_item, remove_item, total_value


class InventoryTests(unittest.TestCase):
    def test_add_item_accumulates_and_returns_inventory(self):
        inventory = {"apple": 2}
        result = add_item(inventory, "apple", 3)
        self.assertIs(result, inventory)
        self.assertEqual(inventory, {"apple": 5})
        add_item(inventory, "pear", 4)
        self.assertEqual(inventory["pear"], 4)

    def test_add_item_rejects_negative_quantity(self):
        inventory = {"apple": 2}
        with self.assertRaises(ValueError):
            add_item(inventory, "apple", -1)
        self.assertEqual(inventory, {"apple": 2})

    def test_remove_item(self):
        inventory = {"apple": 5}
        result = remove_item(inventory, "apple", 2)
        self.assertIs(result, inventory)
        self.assertEqual(inventory, {"apple": 3})
        remove_item(inventory, "apple", 3)
        self.assertNotIn("apple", inventory)

    def test_remove_item_errors(self):
        inventory = {"apple": 2}
        with self.assertRaises(KeyError):
            remove_item(inventory, "pear", 1)
        with self.assertRaises(ValueError):
            remove_item(inventory, "apple", 3)
        self.assertEqual(inventory, {"apple": 2})

    def test_total_value_treats_missing_prices_as_zero(self):
        inventory = {"apple": 2, "pear": 3, "plum": 4}
        prices = {"apple": 1.5, "plum": 0.25, "ignored": 100}
        self.assertEqual(total_value(inventory, prices), 4.0)
        self.assertEqual(total_value({}, {}), 0.0)


if __name__ == "__main__":
    unittest.main()
