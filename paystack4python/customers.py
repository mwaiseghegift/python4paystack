from .baseapi import BaseAPI


class Customer(BaseAPI):
    def create(self, email, first_name=None, last_name=None, phone=None, metadata=None):
        """
        Creates a new paystack customer account

        args:
        email -- Customer's email address
        first_name-- Customer's first name (Optional)
        last_name-- Customer's last name (Optional)
        phone -- optional
        metadata -- a dict of anything else to keep with the customer (Optional)
        """
        url = self._url("/customer/")
        payload = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
        }
        if metadata is not None:
            payload.update({"metadata": metadata})
        return self._handle_request("POST", url, payload)

    def update(self, user_id, email, first_name=None, last_name=None, phone=None, metadata=None):
        """
        Update a customer account given the user id

        args:
        user_id -- id of the customer
        email -- Customer's email address
        first_name-- Customer's first name (Optional)
        last_name-- Customer's last name (Optional)
        phone -- optional
        metadata -- a dict of anything else to keep with the customer (Optional)
        """
        url = self._url("/customer/{}/".format(user_id))
        payload = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
        }
        if metadata is not None:
            payload.update({"metadata": metadata})
        return self._handle_request("PUT", url, payload)

    def getall(self, pagination=10, **filters):
        """
        Gets the customers we have at paystack, in pages of 10 unless pagination says otherwise

        args:
        pagination -- Count of data to return per call
        filters -- page, start_date, end_date, or use_cursor, next and previous (Optional)
        """
        return self._list("/customer", pagination, filters)

    def getone(self, customer_code):
        """
        Gets one customer

        args:
        customer_code -- The customer's code or email address
        """
        return self._get(self._path("/customer/{}", customer_code))

    def validate(self, customer_code, first_name, last_name, bvn, bank_code, account_number,
                 country="NG", type="bank_account", **options):
        """
        Checks a customer's identity. The result arrives later, in a customeridentification webhook

        args:
        customer_code -- The customer's code or email address
        bvn -- Bank Verification Number
        bank_code -- from Bank.getall()
        options -- middle_name, value (Optional)
        """
        return self._send("POST", self._path("/customer/{}/identification", customer_code), {
            "first_name": first_name,
            "last_name": last_name,
            "type": type,
            "country": country,
            "bvn": bvn,
            "bank_code": bank_code,
            "account_number": account_number,
        }, options)

    def set_risk_action(self, customer, risk_action="default"):
        """
        Whitelists or blacklists a customer

        args:
        customer -- The customer's code or email address
        risk_action -- "allow" to whitelist, "deny" to blacklist, or "default"
        """
        return self._send("POST", "/customer/set_risk_action", {"customer": customer, "risk_action": risk_action})

    def initialize_authorization(self, email, channel="direct_debit", **options):
        """
        Asks a customer to allow direct debits. Send them to data["redirect_url"]

        args:
        email -- Customer's email address
        options -- callback_url, use_hosted_url, account (dict of number, bank_code),
                   address (dict of street, city, state) (Optional)
        """
        return self._send("POST", "/customer/authorization/initialize", {"email": email, "channel": channel}, options)

    def verify_authorization(self, reference):
        """
        Checks the outcome of initialize_authorization

        args:
        reference -- the reference that initialize_authorization returned
        """
        return self._get(self._path("/customer/authorization/verify/{}", reference))

    def deactivate_authorization(self, authorization_code):
        """
        Forgets a card or bank account, so that it can no longer be charged
        """
        return self._send("POST", "/customer/authorization/deactivate", {"authorization_code": authorization_code})

    def initialize_direct_debit(self, customer_id, account, address):
        """
        Links a customer's bank account for direct debits

        args:
        customer_id -- id of the customer
        account -- a dict of number and bank_code
        address -- a dict of street, city and state
        """
        return self._send("POST", self._path("/customer/{}/initialize-direct-debit", customer_id), {
            "account": account,
            "address": address,
        })

    def direct_debit_activation_charge(self, customer_id, authorization_id):
        """
        Tries again to take the small charge that activates a linked bank account

        args:
        customer_id -- id of the customer
        authorization_id -- id of the authorization that initialize_direct_debit returned
        """
        return self._send("PUT", self._path("/customer/{}/directdebit-activation-charge", customer_id), {
            "authorization_id": authorization_id,
        })

    def direct_debit_mandates(self, customer_id):
        """
        Gets the direct debit mandates of a customer
        """
        return self._get(self._path("/customer/{}/directdebit-mandate-authorizations", customer_id))
