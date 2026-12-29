from . import utils
from .baseapi import BaseAPI


class PaymentRequest(BaseAPI):
    """
    Invoices that Paystack emails to a customer
    """

    def create(self, customer, amount=None, metadata=None, **options):
        """
        Creates a payment request, and emails it unless send_notification is False

        args:
        customer -- Customer id or code
        amount -- in the smallest unit of the currency. Not needed with line_items
        metadata -- a list of custom fields, or a dict to send as it is (Optional)
        options -- line_items (a list of dicts of name, amount and quantity), tax (a list of dicts
                   of name and amount), currency, due_date, description, send_notification, draft,
                   has_invoice, invoice_number, split_code, redirect_url (Optional)
        """
        options.update(
            amount=None if amount is None else utils.validate_amount(amount),
            metadata=utils.encode_metadata(metadata),
        )
        return self._send("POST", "/paymentrequest", {"customer": customer}, options)

    def update(self, id_or_code, **options):
        """
        Changes a payment request

        args:
        options -- customer, amount, line_items, tax, currency, due_date, description,
                   send_notification, draft, invoice_number, split_code (Optional)
        """
        return self._send("PUT", self._path("/paymentrequest/{}", id_or_code), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all payment requests

        args:
        pagination -- Count of data to return per call
        filters -- page, customer (id), status, currency, include_archive, start_date, end_date (Optional)
        """
        return self._list("/paymentrequest", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one payment request
        """
        return self._get(self._path("/paymentrequest/{}", id_or_code))

    def verify(self, code):
        """
        Checks whether a payment request was paid
        """
        return self._get(self._path("/paymentrequest/verify/{}", code))

    def notify(self, code):
        """
        Emails the customer about a payment request again
        """
        return self._send("POST", self._path("/paymentrequest/notify/{}", code))

    def totals(self):
        """
        Gets how much is pending, paid and in total
        """
        return self._get("/paymentrequest/totals")

    def finalize(self, code, send_notification=None):
        """
        Turns a draft into a real payment request, and emails it unless send_notification is False
        """
        return self._send("POST", self._path("/paymentrequest/finalize/{}", code), options={
            "send_notification": send_notification,
        })

    def archive(self, code):
        """
        Hides a payment request. It can no longer be paid or fetched
        """
        return self._send("POST", self._path("/paymentrequest/archive/{}", code))
