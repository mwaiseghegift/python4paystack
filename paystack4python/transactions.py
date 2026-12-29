from .baseapi import BaseAPI
from . import utils
from .errors import InvalidDataError


class Transaction(BaseAPI):
    def getall(self, start_date=None, end_date=None, status=None, pagination=10, **filters):
        """
        Gets all your transactions

        args:
        pagination -- Count of data to return per call
        from: start date
        to: end date
        status -- "success", "failed" or "abandoned"
        filters -- page, customer, terminalid, settlement, amount, or use_cursor, next and
                   previous (optional)
        """
        filters.update(start_date=start_date or None, end_date=end_date or None, status=status or None)
        return self._list("/transaction", pagination, filters)

    def getone(self, transaction_id):
        """
        Gets one transaction with the given transaction id

        args:
        Transaction_id -- transaction we want to get
        """
        return self._get(self._path("/transaction/{}", transaction_id))

    def timeline(self, id_or_reference):
        """
        Gets the steps the customer went through while paying
        """
        return self._get(self._path("/transaction/timeline/{}", id_or_reference))

    def totals(self, start_date=None, end_date=None):
        """
        Gets transaction totals
        """
        return self._get("/transaction/totals", {"from": start_date, "to": end_date})

    def export(self, **filters):
        """
        Makes a CSV file of transactions. Download it from data["path"] before it expires

        args:
        filters -- start_date, end_date, customer, status, currency, amount, settled,
                   settlement, payment_page (optional)
        """
        return self._list("/transaction/export", None, filters)

    def initialize(
        self, email, amount, plan=None, reference=None, channel=None, metadata=None,
        currency=None, callback_url=None, **options
    ):
        """
        Initialize a transaction and returns the response

        args:
        email -- Customer's email address
        amount -- Amount to charge, in the smallest unit of the currency (KES 50 is 5000)
        plan -- optional
        Reference -- optional. Letters, digits, "-", "." and "=" only
        channel -- a list of the channels to offer, such as ["card", "mobile_money"] (optional)
        metadata -- a list of custom fields, or a dict to send as it is (optional)
        currency -- such as "KES" (optional, the default is the currency of the integration)
        callback_url -- where to send the customer after paying (optional, replaces the one on
                        the dashboard). Always verify() the payment when they come back
        options -- split_code, split, subaccount, transaction_charge, bearer, invoice_limit,
                   label (optional)
        """
        amount = utils.validate_amount(amount)

        if not email:
            raise InvalidDataError("Customer's Email is required for initialization")

        url = self._url("/transaction/initialize")
        payload = {
            "email": email,
            "amount": amount,
        }

        if plan:
            payload.update({"plan": plan})
        if channel:
            payload.update({"channels": channel})
        if reference:
            payload.update({"reference": reference})
        if metadata:
            payload.update({"metadata": utils.encode_metadata(metadata)})
        if currency:
            payload.update({"currency": currency})
        if callback_url:
            payload.update({"callback_url": callback_url})
        payload.update((name, value) for name, value in options.items() if value is not None)

        return self._handle_request("POST", url, payload)

    def charge(self, email, auth_code, amount, reference=None, metadata=None, **options):
        """
        Charges a customer and returns the response

        args:
        auth_code -- Customer's auth code
        email -- Customer's email address
        amount -- Amount to charge
        reference -- optional
        metadata -- a list of custom fields, or a dict to send as it is (optional)
        options -- currency, split_code, split, subaccount, transaction_charge, bearer,
                   channels, queue (optional)
        """
        amount = utils.validate_amount(amount)

        if not email:
            raise InvalidDataError("Customer's Email is required to charge")

        if not auth_code:
            raise InvalidDataError("Customer's Auth code is required to charge")

        url = self._url("/transaction/charge_authorization")
        payload = {
            "authorization_code": auth_code,
            "email": email,
            "amount": amount,
        }

        if reference:
            payload.update({"reference": reference})
        if metadata:
            payload.update({"metadata": utils.encode_metadata(metadata)})
        payload.update((name, value) for name, value in options.items() if value is not None)

        return self._handle_request("POST", url, payload)

    def partial_debit(self, email, auth_code, amount, currency, at_least=None, reference=None):
        """
        Charges as much of an amount as the customer has. Check data["amount"] for what was taken

        args:
        currency -- "NGN" or "GHS"
        at_least -- the smallest amount to take (optional)
        """
        return self._send("POST", "/transaction/partial_debit", {
            "authorization_code": auth_code,
            "email": email,
            "amount": utils.validate_amount(amount),
            "currency": currency,
        }, {"at_least": at_least, "reference": reference})

    def verify(self, reference):
        """
        Verifies a transaction using the provided reference number

        A status of True only says that the check worked. The payment went through if
        data["status"] is "success". Check data["amount"] and data["currency"] too

        args:
        reference -- reference of the transaction to verify
        """

        return self._get(self._path("/transaction/verify/{}", reference))

    def fetch_transfer_banks(self):
        """
        Fetch transfer banks. Bank.getall() can also filter by country or currency
        """

        url = self._url("/bank")
        return self._handle_request("GET", url)

    def create_transfer_customer(self, bank_code, account_number, account_name):
        """
        Create a transfer customer with a Nigerian bank account. For other countries, use
        TransferRecipient.create()
        """
        url = self._url("/transferrecipient")
        payload = {
            "type": "nuban",
            "currency": "NGN",
            "bank_code": bank_code,
            "account_number": account_number,
            "name": account_name,
        }
        return self._handle_request("POST", url, payload)

    def transfer(self, recipient_code, amount, reason, reference=None):
        """
        Initiates transfer to a customer, in NGN. For other currencies, use Transfer.create()
        """
        amount = utils.validate_amount(amount)
        url = self._url("/transfer")
        payload = {
            "amount": amount,
            "reason": reason,
            "recipient": recipient_code,
            "source": "balance",
            "currency": "NGN",
        }
        if reference:
            payload.update({"reference": reference})

        return self._handle_request("POST", url, payload)
