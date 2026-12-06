"""Tools about products."""

from shop_agent.data import PRODUCTS


def get_product_info(product_name: str) -> dict:
    """Looks up a product's price (in dollars), whether it is in stock, and what it does.

    Args:
        product_name: The product's name, for example "smartwatch".

    Returns:
        The product's details, or an error and the list of products we sell.
    """
    product = PRODUCTS.get(product_name.lower())
    if product is None:
        return {
            "error": f"We don't sell {product_name}.",
            "products_we_sell": list(PRODUCTS),
        }
    return product
