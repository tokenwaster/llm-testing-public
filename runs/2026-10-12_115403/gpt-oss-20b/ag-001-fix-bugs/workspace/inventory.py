

def add_item(inventory, name, qty):
    """Add ``qty`` units of ``name`` to ``inventory``.

    Parameters
    ----------
    inventory : dict
        The current inventory mapping item names to quantities.
    name : str
        Name of the item.
    qty : int
        Number of units to add. Must be non‑negative.

    Returns
    -------
    dict
        The updated inventory (the same object is mutated and returned).
    """
    if qty < 0:
        raise ValueError("qty must be non-negative")
    # Accumulate with any existing quantity instead of overwriting.
    inventory[name] = inventory.get(name, 0) + qty
    return inventory


def remove_item(inventory, name, qty):
    """Remove ``qty`` units of ``name`` from ``inventory``.

    Parameters
    ----------
    inventory : dict
        Current inventory mapping names to quantities.
    name : str
        Item to remove.
    qty : int
        Units to subtract. Must not exceed the current quantity.

    Returns
    -------
    dict
        Updated inventory.
    """
    if name not in inventory:
        raise KeyError(name)
    if qty > inventory[name]:
        raise ValueError("not enough stock")
    inventory[name] -= qty
    if inventory[name] == 0:
        del inventory[name]
    return inventory


def total_value(inventory, prices):
    """Return the monetary value of all items in ``inventory``.

    Items that are present in the inventory but missing from ``prices`` contribute
    zero to the total.
    """
    total = 0.0
    for name, qty in inventory.items():
        price = prices.get(name, 0)
        total += qty * price
    return total
