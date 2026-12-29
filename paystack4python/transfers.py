from . import utils
from .baseapi import BaseAPI


class TransferRecipient(BaseAPI):
    def create(self, type, name, account_number=None, bank_code=None, currency=None, **options):
        """
        Adds someone to send money to

        args:
        type -- "nuban" (NGN), "ghipss" (GHS), "kepss" (KES, USD), "basa" (ZAR), "mobile_money" (KES,
                GHS) or "authorization", with an authorization_code
        name -- the name on the account
        account_number -- needed for every type except "authorization"
        bank_code -- from Bank.getall(). Needed for every type except "authorization"
        currency -- such as "KES" (Optional)
        options -- description, authorization_code, metadata (dict) (Optional)
        """
        options.update(account_number=account_number, bank_code=bank_code, currency=currency)
        return self._send("POST", "/transferrecipient", {"type": type, "name": name}, options)

    def create_bulk(self, batch):
        """
        Adds many recipients at once

        args:
        batch -- a list of dicts of the fields that create() takes
        """
        return self._send("POST", "/transferrecipient/bulk", {"batch": batch})

    def getall(self, pagination=10, **filters):
        """
        Gets all recipients

        args:
        pagination -- Count of data to return per call
        filters -- page, start_date, end_date, or use_cursor, next and previous (Optional)
        """
        return self._list("/transferrecipient", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one recipient
        """
        return self._get(self._path("/transferrecipient/{}", id_or_code))

    def update(self, id_or_code, name, email=None):
        """
        Changes the name or email address of a recipient
        """
        return self._send("PUT", self._path("/transferrecipient/{}", id_or_code), {"name": name}, {"email": email})

    def delete(self, id_or_code):
        """
        Deletes a recipient
        """
        return self._send("DELETE", self._path("/transferrecipient/{}", id_or_code))


class Transfer(BaseAPI):
    def create(self, recipient, amount, reference, reason=None, currency=None, **options):
        """
        Sends money from your balance. If data["status"] is "otp", finish it with finalize()

        After a PaystackConnectionError, try again with the same reference. A new reference
        could send the money twice

        args:
        recipient -- Recipient code
        amount -- Amount to send, in the smallest unit of the currency
        reference -- your own unique reference: 16 to 50 lowercase letters, digits, "-" and "_"
        reason -- shown to the person who gets the money (Optional)
        currency -- such as "KES" (Optional, Paystack uses "NGN" if it is left out)
        options -- account_reference, which M-PESA Paybill and Till transfers need (Optional)
        """
        options.update(reason=reason, currency=currency)
        return self._send("POST", "/transfer", {
            "source": "balance",
            "recipient": recipient,
            "amount": utils.validate_amount(amount),
            "reference": reference,
        }, options)

    def create_bulk(self, transfers, currency=None):
        """
        Sends money to many recipients. Turn off the OTP requirement first

        args:
        transfers -- a list of dicts of recipient, amount, reference and reason
        currency -- such as "KES" (Optional)
        """
        return self._send("POST", "/transfer/bulk", {"source": "balance", "transfers": transfers}, {
            "currency": currency,
        })

    def finalize(self, transfer_code, otp):
        """
        Finishes a transfer that needs the one-time password sent to your business phone
        """
        return self._send("POST", "/transfer/finalize_transfer", {"transfer_code": transfer_code, "otp": otp})

    def getall(self, pagination=10, **filters):
        """
        Gets all transfers

        args:
        pagination -- Count of data to return per call
        filters -- page, recipient (id), status, start_date, end_date, or use_cursor, next and
                   previous (Optional)
        """
        return self._list("/transfer", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one transfer
        """
        return self._get(self._path("/transfer/{}", id_or_code))

    def verify(self, reference):
        """
        Checks a transfer by its reference. The money was sent if data["status"] is "success"
        """
        return self._get(self._path("/transfer/verify/{}", reference))

    def export(self, **filters):
        """
        Makes a file of transfers to download

        args:
        filters -- recipient, status, start_date, end_date (Optional)
        """
        return self._list("/transfer/export", None, filters)

    def balance(self):
        """
        Gets the balance of your integration, in each currency
        """
        return self._get("/balance")

    def ledger(self, pagination=10, **filters):
        """
        Gets everything that went in and out of your balance

        args:
        pagination -- Count of data to return per call
        filters -- page, start_date, end_date (Optional)
        """
        return self._list("/balance/ledger", pagination, filters)

    def resend_otp(self, transfer_code, reason="transfer"):
        """
        Sends the one-time password again

        args:
        reason -- "resend_otp" or "transfer"
        """
        return self._send("POST", "/transfer/resend_otp", {"transfer_code": transfer_code, "reason": reason})

    def disable_otp(self):
        """
        Asks to stop needing a one-time password for transfers. Finish with disable_otp_finalize()
        """
        return self._send("POST", "/transfer/disable_otp")

    def disable_otp_finalize(self, otp):
        """
        Confirms disable_otp with the one-time password sent to your business phone
        """
        return self._send("POST", "/transfer/disable_otp_finalize", {"otp": otp})

    def enable_otp(self):
        """
        Needs a one-time password for transfers again
        """
        return self._send("POST", "/transfer/enable_otp")
