"""
Day 10 | Part A — E-Commerce Product Catalog System
Author: Day 10 Assignment
Date: 06/03/2026
"""

from collections import defaultdict


# ─────────────────────────────────────────────
# 1. CATALOG DATA STRUCTURE
# ─────────────────────────────────────────────

catalog = {
    # Electronics (5)
    "SKU001": {"name": "Laptop Pro",        "price": 65000, "category": "electronics", "stock": 15, "rating": 4.5, "tags": ["computer", "work", "portable"]},
    "SKU002": {"name": "Wireless Earbuds",  "price": 2999,  "category": "electronics", "stock": 0,  "rating": 4.1, "tags": ["audio", "wireless", "music"]},
    "SKU003": {"name": "Mechanical Keyboard","price": 4500, "category": "electronics", "stock": 8,  "rating": 4.7, "tags": ["computer", "work", "gaming"]},
    "SKU004": {"name": "USB-C Hub",         "price": 1800,  "category": "electronics", "stock": 22, "rating": 3.9, "tags": ["computer", "portable", "accessories"]},
    "SKU005": {"name": "Webcam HD",         "price": 3200,  "category": "electronics", "stock": 0,  "rating": 4.0, "tags": ["work", "streaming", "accessories"]},

    # Clothing (4)
    "SKU006": {"name": "Denim Jacket",      "price": 1999,  "category": "clothing",    "stock": 30, "rating": 4.2, "tags": ["casual", "winter", "unisex"]},
    "SKU007": {"name": "Running Shoes",     "price": 3500,  "category": "clothing",    "stock": 12, "rating": 4.4, "tags": ["sports", "outdoor", "unisex"]},
    "SKU008": {"name": "Formal Shirt",      "price": 899,   "category": "clothing",    "stock": 0,  "rating": 3.6, "tags": ["formal", "work", "men"]},
    "SKU009": {"name": "Yoga Pants",        "price": 1200,  "category": "clothing",    "stock": 18, "rating": 4.0, "tags": ["sports", "casual", "women"]},

    # Books (3)
    "SKU010": {"name": "Python Crash Course","price": 599,  "category": "books",       "stock": 50, "rating": 4.8, "tags": ["programming", "education", "python"]},
    "SKU011": {"name": "Atomic Habits",     "price": 349,   "category": "books",       "stock": 35, "rating": 4.9, "tags": ["self-help", "productivity", "bestseller"]},
    "SKU012": {"name": "Clean Code",        "price": 699,   "category": "books",       "stock": 0,  "rating": 4.6, "tags": ["programming", "education", "work"]},

    # Food (3)
    "SKU013": {"name": "Dark Chocolate",    "price": 199,   "category": "food",        "stock": 100,"rating": 4.3, "tags": ["snack", "vegan", "bestseller"]},
    "SKU014": {"name": "Whey Protein",      "price": 2499,  "category": "food",        "stock": 0,  "rating": 4.1, "tags": ["sports", "nutrition", "fitness"]},
    "SKU015": {"name": "Green Tea Pack",    "price": 299,   "category": "food",        "stock": 75, "rating": 3.8, "tags": ["beverage", "health", "vegan"]},
}


# ─────────────────────────────────────────────
# 2. CATALOG FUNCTIONS
# ─────────────────────────────────────────────

def search_by_tag(tag: str, cat: dict = catalog) -> dict:
    """
    Returns all products containing a given tag, grouped by tag using defaultdict.

    Args:
        tag: The tag string to search for.
        cat: The catalog dict to search in (defaults to global catalog).

    Returns:
        A dict of {sku: product_info} for all products with that tag.

    Example:
        >>> search_by_tag("work")
        {'SKU001': {...}, 'SKU003': {...}, ...}
    """
    # Build an inverted index: tag -> list of SKUs
    tag_index: defaultdict[str, list] = defaultdict(list)
    for sku, info in cat.items():
        for t in info.get("tags", []):
            tag_index[t].append(sku)

    matched_skus = tag_index.get(tag, [])
    return {sku: cat[sku] for sku in matched_skus}


def out_of_stock(cat: dict = catalog) -> dict:
    """
    Returns all products where stock == 0, using dict comprehension.

    Args:
        cat: The catalog dict (defaults to global catalog).

    Returns:
        A filtered dict of out-of-stock products.

    Example:
        >>> out_of_stock()
        {'SKU002': {...}, 'SKU005': {...}, ...}
    """
    return {
        sku: info
        for sku, info in cat.items()
        if info.get("stock", 0) == 0
    }


def price_range(min_price: float, max_price: float, cat: dict = catalog) -> dict:
    """
    Filters products whose price falls within [min_price, max_price].

    Args:
        min_price: Minimum price (inclusive).
        max_price: Maximum price (inclusive).
        cat: The catalog dict.

    Returns:
        Dict of matching products.

    Example:
        >>> price_range(500, 3000)
        {'SKU002': {...}, 'SKU010': {...}, ...}
    """
    if min_price > max_price:
        print("Warning: min_price is greater than max_price. Returning empty dict.")
        return {}

    return {
        sku: info
        for sku, info in cat.items()
        if min_price <= info.get("price", 0) <= max_price
    }


def category_summary(cat: dict = catalog) -> dict:
    """
    For each category, computes: count, avg_price, avg_rating.
    Uses defaultdict(list) to accumulate values per category.

    Args:
        cat: The catalog dict.

    Returns:
        Dict of {category: {count, avg_price, avg_rating}}.

    Example:
        >>> category_summary()
        {'electronics': {'count': 5, 'avg_price': 15500.0, 'avg_rating': 4.24}}
    """
    groups: defaultdict[str, dict] = defaultdict(lambda: {"prices": [], "ratings": []})

    for info in cat.values():
        category = info.get("category", "unknown")
        groups[category]["prices"].append(info.get("price", 0))
        groups[category]["ratings"].append(info.get("rating", 0))

    summary = {}
    for category, data in groups.items():
        prices  = data["prices"]
        ratings = data["ratings"]
        summary[category] = {
            "count":      len(prices),
            "avg_price":  round(sum(prices) / len(prices), 2) if prices else 0,
            "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0,
        }
    return summary


def apply_discount(category: str, percent: float, cat: dict = catalog) -> dict:
    """
    Returns a new catalog with discounted prices for the given category.
    Does NOT mutate the original catalog.

    Args:
        category: Category name to discount.
        percent:  Discount percentage (0–100).
        cat:      The catalog dict.

    Returns:
        New catalog dict with updated prices for the target category.

    Example:
        >>> discounted = apply_discount("books", 10)
    """
    if not (0 <= percent <= 100):
        raise ValueError(f"Discount percent must be between 0 and 100, got {percent}")

    multiplier = 1 - (percent / 100)

    return {
        sku: (
            {**info, "price": round(info["price"] * multiplier, 2)}
            if info.get("category") == category
            else info
        )
        for sku, info in cat.items()
    }


def merge_catalogs(catalog1: dict, catalog2: dict) -> dict:
    """
    Merges two catalogs. On duplicate SKUs, catalog2 values take precedence
    but prices are averaged to reflect a blended record.

    Args:
        catalog1: First product catalog.
        catalog2: Second product catalog.

    Returns:
        Merged catalog dict.

    Example:
        >>> merged = merge_catalogs(catalog, extra_catalog)
    """
    merged = {**catalog1}  # shallow copy of catalog1

    for sku, info2 in catalog2.items():
        if sku in merged:
            info1 = merged[sku]
            # Conflict resolution: average the price and rating
            merged[sku] = {
                **info2,
                "price":  round((info1.get("price", 0) + info2.get("price", 0)) / 2, 2),
                "rating": round((info1.get("rating", 0) + info2.get("rating", 0)) / 2, 2),
                "stock":  info1.get("stock", 0) + info2.get("stock", 0),  # combine stock
                "tags":   list(set(info1.get("tags", []) + info2.get("tags", []))),  # union tags
            }
        else:
            merged[sku] = info2

    return merged


# ─────────────────────────────────────────────
# 3. DEMO / DRIVER CODE
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import json

    def pprint(label, data):
        print(f"\n{'─'*50}")
        print(f"  {label}")
        print('─'*50)
        print(json.dumps(data, indent=2, default=str))

    pprint("search_by_tag('work')", search_by_tag("work"))
    pprint("out_of_stock()", out_of_stock())
    pprint("price_range(500, 3000)", price_range(500, 3000))
    pprint("category_summary()", category_summary())

    discounted = apply_discount("books", 15)
    book_prices = {sku: info["price"] for sku, info in discounted.items() if info["category"] == "books"}
    pprint("apply_discount('books', 15%) — new book prices", book_prices)

    extra_catalog = {
        "SKU001": {"name": "Laptop Pro v2", "price": 70000, "category": "electronics",
                   "stock": 5, "rating": 4.7, "tags": ["computer", "new"]},
        "SKU016": {"name": "Standing Desk", "price": 12000, "category": "furniture",
                   "stock": 3, "rating": 4.3, "tags": ["work", "ergonomic"]},
    }
    merged = merge_catalogs(catalog, extra_catalog)
    pprint("merge_catalogs() — SKU001 (merged) + SKU016 (new)", {
        "SKU001": merged["SKU001"],
        "SKU016": merged["SKU016"],
    })
