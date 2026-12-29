from . import utils
from .baseapi import BaseAPI


class Subaccount(BaseAPI):
    def create(self, business_name, bank_code, account_number, percentage_charge, metadata=None, **options):
        """
        Adds a bank account that can receive a share of payments

        args:
        business_name -- Name of the business
        bank_code -- from Bank.getall()
        percentage_charge -- the percentage of each payment that the main account keeps
        metadata -- a list of custom fields, or a dict to send as it is (Optional)
        options -- description, primary_contact_email, primary_contact_name,
                   primary_contact_phone (Optional)
        """
        options["metadata"] = utils.encode_metadata(metadata)
        return self._send("POST", "/subaccount", {
            "business_name": business_name,
            "settlement_bank": bank_code,
            "account_number": account_number,
            "percentage_charge": percentage_charge,
        }, options)

    def update(self, id_or_code, bank_code=None, metadata=None, **options):
        """
        Changes a subaccount

        args:
        options -- business_name, description, account_number, active, percentage_charge,
                   primary_contact_email, primary_contact_name, primary_contact_phone (Optional)
        """
        options.update(settlement_bank=bank_code, metadata=utils.encode_metadata(metadata))
        return self._send("PUT", self._path("/subaccount/{}", id_or_code), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all subaccounts

        args:
        pagination -- Count of data to return per call
        filters -- page, active, start_date, end_date (Optional)
        """
        return self._list("/subaccount", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one subaccount
        """
        return self._get(self._path("/subaccount/{}", id_or_code))


class Split(BaseAPI):
    """
    Shares each payment between the main account and one or more subaccounts. Give the
    split_code to Transaction.initialize() or Transaction.charge()
    """

    def create(self, name, type, currency, subaccounts, bearer_type=None, bearer_subaccount=None):
        """
        Creates a split

        args:
        type -- "percentage" or "flat"
        subaccounts -- a list of dicts of subaccount (code) and share
        bearer_type -- who pays the fees: "account", "subaccount", "all" or "all-proportional" (Optional)
        bearer_subaccount -- code of the subaccount that pays, if bearer_type is "subaccount" (Optional)
        """
        return self._send("POST", "/split", {
            "name": name,
            "type": type,
            "currency": currency,
            "subaccounts": subaccounts,
        }, {"bearer_type": bearer_type, "bearer_subaccount": bearer_subaccount})

    def update(self, split_id, **options):
        """
        Changes a split. The type cannot be changed

        args:
        options -- name, active, bearer_type, bearer_subaccount (Optional)
        """
        return self._send("PUT", self._path("/split/{}", split_id), options=options)

    def getall(self, pagination=10, **filters):
        """
        Gets all splits

        args:
        pagination -- Count of data to return per call
        filters -- name, active, sort_by, page, start_date, end_date (Optional)
        """
        return self._list("/split", pagination, filters)

    def getone(self, split_id):
        """
        Gets one split
        """
        return self._get(self._path("/split/{}", split_id))

    def add_subaccount(self, split_id, subaccount, share):
        """
        Adds a subaccount to a split, or changes its share
        """
        return self._send("POST", self._path("/split/{}/subaccount/add", split_id), {
            "subaccount": subaccount,
            "share": share,
        })

    def remove_subaccount(self, split_id, subaccount):
        """
        Takes a subaccount out of a split
        """
        return self._send("POST", self._path("/split/{}/subaccount/remove", split_id), {"subaccount": subaccount})
