"""Banks, account checks and other lookups."""

from .baseapi import BaseAPI


class Bank(BaseAPI):
    def getall(self, country=None, currency=None, pagination=None, **filters):
        """
        Gets the banks and mobile money providers that Paystack supports, with their codes

        args:
        country -- "ghana", "kenya", "nigeria" or "south africa" (Optional)
        currency -- such as "KES" (Optional)
        pagination -- Count of data to return per call, up to 100 (Optional)
        filters -- type, gateway, pay_with_bank, pay_with_bank_transfer, enabled_for_verification,
                   available_for_direct_debit, include_nip_sort_code, use_cursor, next, previous (Optional)
        """
        filters.update(country=country, currency=currency)
        return self._list("/bank", pagination, filters)

    def resolve_account(self, account_number, bank_code):
        """
        Gets the name on a bank account, to check it before sending money
        """
        return self._get("/bank/resolve", {"account_number": account_number, "bank_code": bank_code})

    def validate_account(self, account_name, account_number, account_type, bank_code, country_code,
                         document_type, document_number=None):
        """
        Checks that a bank account belongs to someone. South Africa only

        args:
        account_type -- "personal" or "business"
        country_code -- two letters, such as "ZA"
        document_type -- "identityNumber", "passportNumber" or "businessRegistrationNumber"
        """
        return self._send("POST", "/bank/validate", {
            "account_name": account_name,
            "account_number": account_number,
            "account_type": account_type,
            "bank_code": bank_code,
            "country_code": country_code,
            "document_type": document_type,
        }, {"document_number": document_number})

    def resolve_card(self, card_bin):
        """
        Gets the brand, bank and country of a card

        args:
        card_bin -- the first 6 digits of the card number
        """
        return self._get(self._path("/decision/bin/{}", card_bin))

    def countries(self):
        """
        Gets the countries that Paystack supports
        """
        return self._get("/country")

    def states(self, country):
        """
        Gets the states of a country, for Charge.submit_address()

        args:
        country -- "US", "CA" or "GB"
        """
        return self._get("/address_verification/states", {"country": country})
