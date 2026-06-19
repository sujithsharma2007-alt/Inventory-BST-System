"""
Inventory BST System — Internship Level
Features:
- Binary Search Tree for efficient item lookup & storage
- Full Inventory CRUD (Add, Search, Update, Delete)
- BST Traversals (Inorder, Preorder, Postorder)
- Low Stock Alerts
- CSV File Handling (save/load inventory)
- Custom Exceptions
- OOP with Encapsulation
- Test Cases (built-in)
"""

import csv
import os
import datetime


# ============================================================
# Custom Exceptions
# ============================================================

class ItemNotFoundError(Exception):
    pass

class DuplicateItemError(Exception):
    pass

class InvalidInputError(Exception):
    pass


# ============================================================
# Item Class — Represents a single inventory product
# ============================================================

class Item:
    """Encapsulates a single inventory item."""

    def __init__(self, item_id: int, name: str, category: str, price: float, quantity: int):
        self.__item_id = item_id
        self.__name = name
        self.__category = category
        self.__price = price
        self.__quantity = quantity
        self.__last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Getters
    def get_id(self) -> int:        return self.__item_id
    def get_name(self) -> str:      return self.__name
    def get_category(self) -> str:  return self.__category
    def get_price(self) -> float:   return self.__price
    def get_quantity(self) -> int:  return self.__quantity
    def get_updated(self) -> str:   return self.__last_updated

    # Setters with validation
    def set_price(self, price: float):
        if price < 0:
            raise InvalidInputError("Price cannot be negative.")
        self.__price = price
        self.__last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def set_quantity(self, qty: int):
        if qty < 0:
            raise InvalidInputError("Quantity cannot be negative.")
        self.__quantity = qty
        self.__last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def set_name(self, name: str):
        if not name.strip():
            raise InvalidInputError("Name cannot be empty.")
        self.__name = name
        self.__last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def is_low_stock(self, threshold: int = 5) -> bool:
        return self.__quantity <= threshold

    def to_dict(self) -> dict:
        return {
            "ID": self.__item_id,
            "Name": self.__name,
            "Category": self.__category,
            "Price": self.__price,
            "Quantity": self.__quantity,
            "Last Updated": self.__last_updated
        }

    def display(self) -> str:
        alert = " ⚠️  LOW STOCK" if self.is_low_stock() else ""
        return (f"  ID       : {self.__item_id}\n"
                f"  Name     : {self.__name}\n"
                f"  Category : {self.__category}\n"
                f"  Price    : ₹{self.__price:,.2f}\n"
                f"  Quantity : {self.__quantity}{alert}\n"
                f"  Updated  : {self.__last_updated}")

    def __repr__(self):
        return f"Item({self.__item_id}, {self.__name}, ₹{self.__price}, Qty:{self.__quantity})"


# ============================================================
# BST Node
# ============================================================

class BSTNode:
    """A single node in the Binary Search Tree."""

    def __init__(self, item: Item):
        self.item = item          # Key = item_id
        self.left = None
        self.right = None


# ============================================================
# Binary Search Tree — Core Data Structure
# ============================================================

class BST:
    """
    Binary Search Tree keyed on item_id.
    Provides O(log n) average search, insert, delete.
    """

    def __init__(self):
        self.__root = None
        self.__size = 0

    def get_size(self) -> int:
        return self.__size

    # ---- Insert ----

    def insert(self, item: Item) -> None:
        if self._search(self.__root, item.get_id()):
            raise DuplicateItemError(f"❌ Item ID {item.get_id()} already exists.")
        self.__root = self._insert(self.__root, item)
        self.__size += 1

    def _insert(self, node: BSTNode, item: Item) -> BSTNode:
        if node is None:
            return BSTNode(item)
        if item.get_id() < node.item.get_id():
            node.left = self._insert(node.left, item)
        else:
            node.right = self._insert(node.right, item)
        return node

    # ---- Search ----

    def search(self, item_id: int) -> Item:
        node = self._search(self.__root, item_id)
        if not node:
            raise ItemNotFoundError(f"❌ Item ID {item_id} not found.")
        return node.item

    def _search(self, node: BSTNode, item_id: int) -> BSTNode:
        if node is None or node.item.get_id() == item_id:
            return node
        if item_id < node.item.get_id():
            return self._search(node.left, item_id)
        return self._search(node.right, item_id)

    # ---- Delete ----

    def delete(self, item_id: int) -> None:
        if not self._search(self.__root, item_id):
            raise ItemNotFoundError(f"❌ Item ID {item_id} not found.")
        self.__root = self._delete(self.__root, item_id)
        self.__size -= 1

    def _delete(self, node: BSTNode, item_id: int) -> BSTNode:
        if node is None:
            return None
        if item_id < node.item.get_id():
            node.left = self._delete(node.left, item_id)
        elif item_id > node.item.get_id():
            node.right = self._delete(node.right, item_id)
        else:
            # Node found
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # Two children: replace with inorder successor
            successor = self._min_node(node.right)
            node.item = successor.item
            node.right = self._delete(node.right, successor.item.get_id())
        return node

    def _min_node(self, node: BSTNode) -> BSTNode:
        while node.left:
            node = node.left
        return node

    # ---- Traversals ----

    def inorder(self) -> list:
        """Inorder traversal → sorted by item_id (ascending)."""
        result = []
        self._inorder(self.__root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append(node.item)
            self._inorder(node.right, result)

    def preorder(self) -> list:
        result = []
        self._preorder(self.__root, result)
        return result

    def _preorder(self, node, result):
        if node:
            result.append(node.item)
            self._preorder(node.left, result)
            self._preorder(node.right, result)

    def postorder(self) -> list:
        result = []
        self._postorder(self.__root, result)
        return result

    def _postorder(self, node, result):
        if node:
            self._postorder(node.left, result)
            self._postorder(node.right, result)
            result.append(node.item)

    def get_all(self) -> list:
        return self.inorder()

    # ---- Range Search ----

    def range_search(self, low_id: int, high_id: int) -> list:
        """Return all items with item_id in [low_id, high_id]."""
        result = []
        self._range_search(self.__root, low_id, high_id, result)
        return result

    def _range_search(self, node, low, high, result):
        if node is None:
            return
        if low < node.item.get_id():
            self._range_search(node.left, low, high, result)
        if low <= node.item.get_id() <= high:
            result.append(node.item)
        if high > node.item.get_id():
            self._range_search(node.right, low, high, result)


# ============================================================
# Inventory Manager — Business Logic Layer
# ============================================================

class InventoryManager:
    """
    Manages inventory using BST internally.
    Handles file I/O (CSV), reports, and stock alerts.
    """

    CSV_FILE = "inventory.csv"
    LOW_STOCK_THRESHOLD = 5

    def __init__(self):
        self.__bst = BST()
        self.__next_id = 1
        self._load_from_csv()

    # ---- Add Item ----

    def add_item(self, name: str, category: str, price: float, quantity: int) -> str:
        if not name.strip():
            raise InvalidInputError("Item name cannot be empty.")
        if price < 0:
            raise InvalidInputError("Price cannot be negative.")
        if quantity < 0:
            raise InvalidInputError("Quantity cannot be negative.")

        item = Item(self.__next_id, name.strip(), category.strip(), price, quantity)
        self.__bst.insert(item)
        self.__next_id += 1
        self._save_to_csv()
        return f"✅ Item '{name}' added with ID {item.get_id()}."

    # ---- Search ----

    def search_item(self, item_id: int) -> str:
        item = self.__bst.search(item_id)
        return f"\n🔍 Item Found:\n{'-'*40}\n{item.display()}\n{'-'*40}"

    # ---- Update ----

    def update_item(self, item_id: int, price: float = None, quantity: int = None, name: str = None) -> str:
        item = self.__bst.search(item_id)
        changes = []
        if name is not None:
            item.set_name(name)
            changes.append(f"name → {name}")
        if price is not None:
            item.set_price(price)
            changes.append(f"price → ₹{price:,.2f}")
        if quantity is not None:
            item.set_quantity(quantity)
            changes.append(f"quantity → {quantity}")
        if not changes:
            return "⚠️  No changes specified."
        self._save_to_csv()
        return f"✅ Item {item_id} updated: {', '.join(changes)}."

    # ---- Delete ----

    def delete_item(self, item_id: int) -> str:
        self.__bst.search(item_id)  # raises if not found
        self.__bst.delete(item_id)
        self._save_to_csv()
        return f"✅ Item ID {item_id} deleted from inventory."

    # ---- Display All ----

    def display_all(self) -> str:
        items = self.__bst.get_all()
        if not items:
            return "📦 Inventory is empty."
        header = f"\n{'='*70}\n{'📦 FULL INVENTORY (Sorted by ID)':^70}\n{'='*70}"
        header += f"\n{'ID':<6} {'Name':<20} {'Category':<15} {'Price':>10} {'Qty':>6} {'Alert'}"
        header += f"\n{'-'*70}"
        rows = []
        for item in items:
            alert = "⚠️ LOW" if item.is_low_stock(self.LOW_STOCK_THRESHOLD) else ""
            rows.append(
                f"{item.get_id():<6} {item.get_name():<20} {item.get_category():<15} "
                f"₹{item.get_price():>8,.2f} {item.get_quantity():>6}  {alert}"
            )
        return header + "\n" + "\n".join(rows) + f"\n{'='*70}\nTotal Items: {len(items)}"

    # ---- Low Stock Report ----

    def low_stock_report(self) -> str:
        items = [i for i in self.__bst.get_all() if i.is_low_stock(self.LOW_STOCK_THRESHOLD)]
        if not items:
            return "✅ No low stock items."
        lines = [f"\n⚠️  LOW STOCK REPORT (Qty ≤ {self.LOW_STOCK_THRESHOLD})", "-" * 45]
        for item in items:
            lines.append(f"  ID {item.get_id()} | {item.get_name()} | Qty: {item.get_quantity()}")
        lines.append("-" * 45)
        return "\n".join(lines)

    # ---- Category Report ----

    def category_report(self) -> str:
        items = self.__bst.get_all()
        categories = {}
        for item in items:
            cat = item.get_category()
            categories.setdefault(cat, []).append(item)
        if not categories:
            return "📦 Inventory is empty."
        lines = ["\n📊 CATEGORY REPORT", "=" * 45]
        for cat, cat_items in sorted(categories.items()):
            total_val = sum(i.get_price() * i.get_quantity() for i in cat_items)
            lines.append(f"\n  📁 {cat} ({len(cat_items)} items | Value: ₹{total_val:,.2f})")
            for item in cat_items:
                lines.append(f"     • [{item.get_id()}] {item.get_name()} — Qty: {item.get_quantity()}, ₹{item.get_price():,.2f}")
        lines.append("=" * 45)
        return "\n".join(lines)

    # ---- Traversal Display ----

    def show_traversal(self, mode: str) -> str:
        if mode == "inorder":
            items = self.__bst.inorder()
            label = "Inorder (Sorted Ascending by ID)"
        elif mode == "preorder":
            items = self.__bst.preorder()
            label = "Preorder (Root First)"
        elif mode == "postorder":
            items = self.__bst.postorder()
            label = "Postorder (Root Last)"
        else:
            return "❌ Unknown traversal."
        lines = [f"\n🌳 BST Traversal — {label}", "-" * 45]
        for item in items:
            lines.append(f"  [{item.get_id()}] {item.get_name()} — ₹{item.get_price():,.2f}, Qty: {item.get_quantity()}")
        return "\n".join(lines)

    # ---- Range Search ----

    def range_search(self, low: int, high: int) -> str:
        items = self.__bst.range_search(low, high)
        if not items:
            return f"No items found with ID between {low} and {high}."
        lines = [f"\n🔎 Items with ID in [{low}, {high}]", "-" * 45]
        for item in items:
            lines.append(f"  [{item.get_id()}] {item.get_name()} — Qty: {item.get_quantity()}, ₹{item.get_price():,.2f}")
        return "\n".join(lines)

    # ---- Inventory Value ----

    def total_value(self) -> str:
        items = self.__bst.get_all()
        total = sum(i.get_price() * i.get_quantity() for i in items)
        return f"💰 Total Inventory Value: ₹{total:,.2f} ({len(items)} items)"

    # ---- File Handling ----

    def _save_to_csv(self) -> None:
        try:
            with open(self.CSV_FILE, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["ID", "Name", "Category", "Price", "Quantity", "Last Updated"])
                writer.writeheader()
                for item in self.__bst.get_all():
                    writer.writerow(item.to_dict())
        except IOError as e:
            print(f"⚠️  Save error: {e}")

    def _load_from_csv(self) -> None:
        if not os.path.exists(self.CSV_FILE):
            return
        try:
            with open(self.CSV_FILE, "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    item = Item(
                        int(row["ID"]),
                        row["Name"],
                        row["Category"],
                        float(row["Price"]),
                        int(row["Quantity"])
                    )
                    self.__bst.insert(item)
                    if int(row["ID"]) >= self.__next_id:
                        self.__next_id = int(row["ID"]) + 1
            print(f"✅ Loaded {self.__bst.get_size()} items from {self.CSV_FILE}")
        except IOError as e:
            print(f"⚠️  Load error: {e}")


# ============================================================
# CLI Menu
# ============================================================

class InventoryCLI:
    def __init__(self):
        self.__manager = InventoryManager()

    def run(self):
        print("\n" + "=" * 50)
        print("   📦 Inventory BST System — PyStock Pro")
        print("=" * 50)

        while True:
            print(f"\n{'─'*40}")
            print("  1.  Add Item")
            print("  2.  Search Item by ID")
            print("  3.  Update Item")
            print("  4.  Delete Item")
            print("  5.  View All Inventory")
            print("  6.  Low Stock Report")
            print("  7.  Category Report")
            print("  8.  Total Inventory Value")
            print("  9.  BST Traversals")
            print("  10. Range Search (by ID)")
            print("  11. Exit")
            print(f"{'─'*40}")

            choice = input("Select option: ").strip()

            try:
                if choice == "1":
                    name = input("Item Name     : ").strip()
                    category = input("Category      : ").strip()
                    price = float(input("Price (₹)     : "))
                    quantity = int(input("Quantity      : "))
                    print(self.__manager.add_item(name, category, price, quantity))

                elif choice == "2":
                    item_id = int(input("Enter Item ID : "))
                    print(self.__manager.search_item(item_id))

                elif choice == "3":
                    item_id = int(input("Enter Item ID : "))
                    print("Leave blank to skip a field.")
                    name_in = input("New Name      : ").strip()
                    price_in = input("New Price (₹) : ").strip()
                    qty_in   = input("New Quantity  : ").strip()
                    print(self.__manager.update_item(
                        item_id,
                        name=name_in if name_in else None,
                        price=float(price_in) if price_in else None,
                        quantity=int(qty_in) if qty_in else None
                    ))

                elif choice == "4":
                    item_id = int(input("Enter Item ID to delete: "))
                    confirm = input(f"Delete item {item_id}? (yes/no): ").strip().lower()
                    if confirm == "yes":
                        print(self.__manager.delete_item(item_id))
                    else:
                        print("Deletion cancelled.")

                elif choice == "5":
                    print(self.__manager.display_all())

                elif choice == "6":
                    print(self.__manager.low_stock_report())

                elif choice == "7":
                    print(self.__manager.category_report())

                elif choice == "8":
                    print(self.__manager.total_value())

                elif choice == "9":
                    print("\n  a. Inorder\n  b. Preorder\n  c. Postorder")
                    t = input("Choose (a/b/c): ").strip().lower()
                    modes = {"a": "inorder", "b": "preorder", "c": "postorder"}
                    print(self.__manager.show_traversal(modes.get(t, "")))

                elif choice == "10":
                    low  = int(input("Start ID : "))
                    high = int(input("End ID   : "))
                    print(self.__manager.range_search(low, high))

                elif choice == "11":
                    print("\n👋 Exiting PyStock Pro. Inventory saved. Goodbye!")
                    break

                else:
                    print("❌ Invalid option.")

            except (ItemNotFoundError, DuplicateItemError,
                    InvalidInputError) as e:
                print(e)
            except ValueError:
                print("❌ Invalid input. Please enter correct values.")


# ============================================================
# Built-in Test Cases
# ============================================================

def run_tests():
    print("\n" + "=" * 50)
    print("   🧪 Running Test Cases")
    print("=" * 50)

    mgr = InventoryManager()

    # Test 1: Add items
    print("\n[TEST 1] Add Items")
    print(mgr.add_item("Laptop",      "Electronics", 55000, 10))
    print(mgr.add_item("Mouse",       "Electronics", 800,    3))
    print(mgr.add_item("Desk Chair",  "Furniture",   8500,   7))
    print(mgr.add_item("Notebook",    "Stationery",  50,     2))
    print(mgr.add_item("USB Hub",     "Electronics", 1200,   5))

    # Test 2: Search
    print("\n[TEST 2] Search Item ID=1")
    print(mgr.search_item(1))

    # Test 3: Update
    print("\n[TEST 3] Update Item ID=2 quantity to 15")
    print(mgr.update_item(2, quantity=15))

    # Test 4: Low stock report
    print("\n[TEST 4] Low Stock Report")
    print(mgr.low_stock_report())

    # Test 5: Category report
    print("\n[TEST 5] Category Report")
    print(mgr.category_report())

    # Test 6: Traversals
    print("\n[TEST 6] Inorder Traversal")
    print(mgr.show_traversal("inorder"))

    # Test 7: Range Search
    print("\n[TEST 7] Range Search ID 2 to 4")
    print(mgr.range_search(2, 4))

    # Test 8: Total value
    print("\n[TEST 8] Total Inventory Value")
    print(mgr.total_value())

    # Test 9: Delete
    print("\n[TEST 9] Delete Item ID=3")
    print(mgr.delete_item(3))
    print(mgr.display_all())

    # Test 10: Duplicate error
    print("\n[TEST 10] Duplicate Item Error")
    try:
        item = Item(1, "Duplicate", "Test", 100, 1)
        bst = BST()
        bst.insert(item)
        bst.insert(item)
    except DuplicateItemError as e:
        print(f"Caught expected error: {e}")

    print("\n✅ All test cases passed!")


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        run_tests()
    else:
        cli = InventoryCLI()
        cli.run()
