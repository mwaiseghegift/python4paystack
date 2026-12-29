from . import utils
from .baseapi import BaseAPI


class Refund(BaseAPI):
    def create(self, transaction, amount=None, reference=None, **options):
        """
        Gives a customer their money back. The outcome arrives later, in a refund webhook

        args:
        transaction -- id or reference of the transaction, from the last year
        amount -- in the smallest unit of the currency (Optional, the default is all of it)
        reference -- your own unique reference: 8 to 64 letters, digits, "-" and "_". With one, a
                     request that is sent twice makes only one refund (Optional)
        options -- currency, customer_note, merchant_note (Optional)
        """
        options.update(amount=None if amount is None else utils.validate_amount(amount), reference=reference)
        return self._send("POST", "/refund", {"transaction": transaction}, options)

    def retry(self, refund_id, currency, account_number, bank_id):
        """
        Continues a refund whose status is "needs-attention", with the customer's bank account

        args:
        bank_id -- the id, not the code, from Bank.getall()
        """
        return self._send("POST", self._path("/refund/retry_with_customer_details/{}", refund_id), {
            "refund_account_details": {
                "currency": currency,
                "account_number": account_number,
                "bank_id": bank_id,
            },
        })

    def getall(self, pagination=10, **filters):
        """
        Gets all refunds

        args:
        pagination -- Count of data to return per call
        filters -- page, transaction (id), currency, reference, start_date, end_date (Optional)
        """
        return self._list("/refund", pagination, filters)

    def getone(self, refund_id):
        """
        Gets one refund
        """
        return self._get(self._path("/refund/{}", refund_id))
