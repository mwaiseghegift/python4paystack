"""Selling with Paystack's own pages: payment pages, products, storefronts and orders."""

from . import utils
from .baseapi import BaseAPI


class Page(BaseAPI):
    def create(self, name, amount=None, **options):
        """
        Creates a payment page at https://paystack.com/pay/[slug]

        args:
        amount -- in the smallest unit of the currency (Optional, the customer chooses if left out)
        options -- description, currency, slug, type ("payment", "subscription", "product" or
                   "plan"), plan, fixed_amount, split_code, metadata (dict), redirect_url,
                   success_message, notification_email, collect_phone, custom_fields (Optional)
        """
        options["amount"] = None if amount is None else utils.validate_amount(amount)
        return self._send("POST", "/page", {"name": name}, options)

    def update(self, id_or_slug, **options):
        """
        Changes a payment page

        args:
        options -- name, description, amount, active (Optional)
        """
        return self._send("PUT", self._path("/page/{}", id_or_slug), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all payment pages

        args:
        pagination -- Count of data to return per call
        filters -- page, start_date, end_date (Optional)
        """
        return self._list("/page", pagination, filters)

    def getone(self, id_or_slug):
        """
        Gets one payment page
        """
        return self._get(self._path("/page/{}", id_or_slug))

    def check_slug(self, slug):
        """
        Checks whether a slug is free to use
        """
        return self._get(self._path("/page/check_slug_availability/{}", slug))

    def add_products(self, page_id, products):
        """
        Puts products on a payment page

        args:
        products -- a list of product ids
        """
        return self._send("POST", self._path("/page/{}/product", page_id), {"product": products})


class Product(BaseAPI):
    def create(self, name, description, price, currency, **options):
        """
        Creates a product

        args:
        price -- in the smallest unit of the currency
        options -- unlimited, quantity, split_code, metadata (Optional)
        """
        return self._send("POST", "/product", {
            "name": name,
            "description": description,
            "price": utils.validate_amount(price),
            "currency": currency,
        }, options)

    def update(self, product_id, **options):
        """
        Changes a product

        args:
        options -- name, description, price, currency, unlimited, quantity, split_code, metadata (Optional)
        """
        return self._send("PUT", self._path("/product/{}", product_id), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all products

        args:
        pagination -- Count of data to return per call
        filters -- page, active, start_date, end_date (Optional)
        """
        return self._list("/product", pagination, filters)

    def getone(self, product_id):
        """
        Gets one product
        """
        return self._get(self._path("/product/{}", product_id))

    def delete(self, product_id):
        """
        Deletes a product
        """
        return self._send("DELETE", self._path("/product/{}", product_id))


class Storefront(BaseAPI):
    def create(self, name, **options):
        """
        Creates a storefront

        args:
        options -- slug, currency, description (Optional)
        """
        return self._send("POST", "/storefront", {"name": name}, options)

    def update(self, storefront_id, **options):
        """
        Changes a storefront

        args:
        options -- name, slug, description (Optional)
        """
        return self._send("PUT", self._path("/storefront/{}", storefront_id), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all storefronts

        args:
        pagination -- Count of data to return per call
        filters -- page, status ("active" or "inactive") (Optional)
        """
        return self._list("/storefront", pagination, filters)

    def getone(self, storefront_id):
        """
        Gets one storefront
        """
        return self._get(self._path("/storefront/{}", storefront_id))

    def delete(self, storefront_id):
        """
        Deletes a storefront
        """
        return self._send("DELETE", self._path("/storefront/{}", storefront_id))

    def check_slug(self, slug):
        """
        Checks whether a slug is free to use
        """
        return self._get(self._path("/storefront/verify/{}", slug))

    def orders(self, storefront_id):
        """
        Gets the orders made in a storefront
        """
        return self._get(self._path("/storefront/{}/order", storefront_id))

    def add_products(self, storefront_id, products):
        """
        Puts products in a storefront

        args:
        products -- a list of product ids
        """
        return self._send("POST", self._path("/storefront/{}/product", storefront_id), {"products": products})

    def products(self, storefront_id):
        """
        Gets the products in a storefront
        """
        return self._get(self._path("/storefront/{}/product", storefront_id))

    def publish(self, storefront_id):
        """
        Opens a storefront to customers
        """
        return self._send("POST", self._path("/storefront/{}/publish", storefront_id))

    def duplicate(self, storefront_id):
        """
        Makes a copy of a storefront
        """
        return self._send("POST", self._path("/storefront/{}/duplicate", storefront_id))


class Order(BaseAPI):
    def create(self, customer, line_items, **options):
        """
        Creates an order

        args:
        customer -- Customer code or id
        line_items -- a list of dicts of product (id) and quantity
        options -- any other field to send (Optional)
        """
        return self._send("POST", "/order", {"customer": customer, "line_items": line_items}, options)

    def getall(self, pagination=10, **filters):
        """
        Gets all orders

        args:
        pagination -- Count of data to return per call
        filters -- page, start_date, end_date (Optional)
        """
        return self._list("/order", pagination, filters)

    def getone(self, order_id):
        """
        Gets one order
        """
        return self._get(self._path("/order/{}", order_id))

    def for_product(self, product_id):
        """
        Gets the orders for a product
        """
        return self._get(self._path("/order/product/{}", product_id))

    def validate(self, code):
        """
        Checks a pay-for-me order by its code
        """
        return self._get(self._path("/order/{}/validate", code))
