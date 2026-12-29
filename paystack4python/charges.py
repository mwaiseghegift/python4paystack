from . import utils
from .baseapi import BaseAPI


class Charge(BaseAPI):
    """
    Charges a customer without the Paystack checkout page. data["status"] says what to do next:
    "send_pin", "send_otp", "send_phone", "send_birthday" and "send_address" each have a submit
    method here, "pay_offline" means the customer has to finish on their phone, and "pending"
    means to wait for the webhook, or to check() after 10 seconds or more
    """

    def create(self, email, amount, metadata=None, **options):
        """
        Starts a charge. Give one way to pay

        args:
        email -- Customer's email address
        amount -- Amount to charge, in the smallest unit of the currency (KES 50 is 5000)
        metadata -- a dict of anything else to keep with the payment (Optional)
        options -- one way to pay: mobile_money (such as {"phone": "+2547...", "provider": "mpesa"}),
                   bank, bank_transfer, ussd, qr, eft, capitec_pay, direct_debit or authorization_code.
                   Also currency, reference, pin, birthday, device_id, split_code, subaccount,
                   transaction_charge, bearer (Optional)
        """
        options["metadata"] = metadata
        return self._send("POST", "/charge", {"email": email, "amount": utils.validate_amount(amount)}, options)

    def submit_pin(self, pin, reference):
        """
        Sends the card PIN that the customer gave
        """
        return self._send("POST", "/charge/submit_pin", {"pin": pin, "reference": reference})

    def submit_otp(self, otp, reference):
        """
        Sends the one-time password that the customer gave
        """
        return self._send("POST", "/charge/submit_otp", {"otp": otp, "reference": reference})

    def submit_phone(self, phone, reference):
        """
        Sends the phone number that the customer gave
        """
        return self._send("POST", "/charge/submit_phone", {"phone": phone, "reference": reference})

    def submit_birthday(self, birthday, reference):
        """
        Sends the birthday that the customer gave, such as "2016-09-21"
        """
        return self._send("POST", "/charge/submit_birthday", {"birthday": birthday, "reference": reference})

    def submit_address(self, address, city, state, zip_code, reference):
        """
        Sends the billing address that the customer gave
        """
        return self._send("POST", "/charge/submit_address", {
            "address": address,
            "city": city,
            "state": state,
            "zip_code": zip_code,
            "reference": reference,
        })

    def check(self, reference):
        """
        Checks a charge that is pending. Wait 10 seconds or more between checks
        """
        return self._get(self._path("/charge/{}", reference))


class BulkCharge(BaseAPI):
    def create(self, charges):
        """
        Charges many saved cards or accounts in one batch

        args:
        charges -- a list of dicts of authorization, amount and reference
        """
        return self._handle_request("POST", self._url("/bulkcharge"), list(charges))

    def getall(self, pagination=10, **filters):
        """
        Gets all batches

        args:
        pagination -- Count of data to return per call
        filters -- page, status, start_date, end_date (Optional)
        """
        return self._list("/bulkcharge", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one batch, with how many charges are left
        """
        return self._get(self._path("/bulkcharge/{}", id_or_code))

    def charges(self, id_or_code, pagination=10, **filters):
        """
        Gets the charges in a batch

        args:
        pagination -- Count of data to return per call
        filters -- status ("pending", "success" or "failed"), page, start_date, end_date (Optional)
        """
        return self._list(self._path("/bulkcharge/{}/charges", id_or_code), pagination, filters)

    def pause(self, batch_code):
        """
        Stops a batch for now
        """
        return self._get(self._path("/bulkcharge/pause/{}", batch_code))

    def resume(self, batch_code):
        """
        Continues a batch that was paused
        """
        return self._get(self._path("/bulkcharge/resume/{}", batch_code))


class Preauthorization(BaseAPI):
    """
    Holds an amount on a customer's card, to charge later. South Africa only
    """

    def initialize(self, email, amount, currency="ZAR", metadata=None, **options):
        """
        Starts a hold for a new customer. Send them to data["authorization_url"]

        args:
        email -- Customer's email address
        amount -- Amount to hold, in the smallest unit of the currency
        metadata -- a list of custom fields, or a dict to send as it is (Optional)
        options -- reference, callback_url, split_code, split, transaction_charge, bearer,
                   expire_action ("release" or "capture"), expire_after_days (Optional)
        """
        options["metadata"] = utils.encode_metadata(metadata)
        return self._send("POST", "/preauthorization/initialize", {
            "email": email,
            "amount": utils.validate_amount(amount),
            "currency": currency,
        }, options)

    def reserve(self, email, amount, authorization_code, currency="ZAR", reference=None):
        """
        Holds an amount on a card that the customer has used before
        """
        return self._send("POST", "/preauthorization/reserve_authorization", {
            "email": email,
            "amount": utils.validate_amount(amount),
            "authorization_code": authorization_code,
            "currency": currency,
        }, {"reference": reference})

    def capture(self, reference, amount, currency="ZAR"):
        """
        Charges an amount that was held
        """
        return self._send("POST", "/preauthorization/capture", {
            "reference": reference,
            "amount": utils.validate_amount(amount),
            "currency": currency,
        })

    def release(self, reference):
        """
        Gives up a hold, so that the customer can use the money again
        """
        return self._send("POST", "/preauthorization/release", {"reference": reference})

    def verify(self, reference):
        """
        Checks a hold. data["status"] is "authorized", "captured" or "released", among others
        """
        return self._get(self._path("/preauthorization/verify/{}", reference))

    def getall(self, pagination=10, **filters):
        """
        Gets all holds

        args:
        pagination -- Count of data to return per call
        filters -- page, customer, status, amount, start_date, end_date (Optional)
        """
        return self._list("/preauthorization", pagination, filters)


class CapitecPay(BaseAPI):
    """
    Give this class your public key (pk_...), not the secret key. South Africa only
    """

    def requery(self, reference):
        """
        Checks a Capitec Pay charge. Start 90 seconds after the charge, and wait 10 seconds or
        more between checks
        """
        return self._get(self._path("/capitec-pay/requery/{}", reference))
