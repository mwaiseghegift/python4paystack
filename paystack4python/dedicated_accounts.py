from .baseapi import BaseAPI


class DedicatedAccount(BaseAPI):
    """
    Bank account numbers of their own for your customers. Nigeria and Ghana only
    """

    def create(self, customer, preferred_bank=None, **options):
        """
        Gives an existing customer an account number

        args:
        customer -- Customer id or code
        preferred_bank -- provider_slug from providers() (Optional)
        options -- subaccount, split_code, first_name, last_name, phone (Optional)
        """
        options["preferred_bank"] = preferred_bank
        return self._send("POST", "/dedicated_account", {"customer": customer}, options)

    def assign(self, email, first_name, last_name, phone, preferred_bank, country="NG", **options):
        """
        Creates a customer, checks their identity and gives them an account number. The outcome
        arrives later, in a dedicatedaccount.assign webhook

        args:
        preferred_bank -- provider_slug from providers()
        country -- "NG" or "GH"
        options -- middle_name, account_number, bvn, bank_code, subaccount, split_code (Optional)
        """
        return self._send("POST", "/dedicated_account/assign", {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone,
            "preferred_bank": preferred_bank,
            "country": country,
        }, options)

    def getall(self, pagination=10, **filters):
        """
        Gets all dedicated accounts

        args:
        pagination -- Count of data to return per call
        filters -- page, active, currency, provider_slug, bank_id, customer (id), or use_cursor,
                   next and previous (Optional)
        """
        return self._list("/dedicated_account", pagination, filters)

    def getone(self, account_id):
        """
        Gets one dedicated account
        """
        return self._get(self._path("/dedicated_account/{}", account_id))

    def requery(self, account_number, provider_slug, date=None):
        """
        Looks for payments into an account that have not shown up yet

        args:
        date -- the day of the payment, such as "2023-05-30" (Optional)
        """
        return self._get("/dedicated_account/requery", {
            "account_number": account_number,
            "provider_slug": provider_slug,
            "date": date,
        })

    def deactivate(self, account_id):
        """
        Closes a dedicated account
        """
        return self._send("DELETE", self._path("/dedicated_account/{}", account_id))

    def add_split(self, customer=None, **options):
        """
        Shares the payments into a dedicated account

        args:
        customer -- Customer id or code
        options -- split_code or subaccount, preferred_bank, account_number (Optional)
        """
        options["customer"] = customer
        return self._send("POST", "/dedicated_account/split", options=options)

    def remove_split(self, account_number):
        """
        Stops sharing the payments into a dedicated account
        """
        return self._send("DELETE", "/dedicated_account/split", {"account_number": account_number})

    def providers(self):
        """
        Gets the banks that can provide dedicated accounts
        """
        return self._get("/dedicated_account/available_providers")
