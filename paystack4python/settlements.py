from .baseapi import BaseAPI


class Settlement(BaseAPI):
    def getall(self, pagination=10, **filters):
        """
        Gets the payouts to your bank account

        args:
        pagination -- Count of data to return per call
        filters -- page, status ("pending", "success" or "failed"), subaccount (id, or "none"
                   for the main account), start_date, end_date (Optional)
        """
        return self._list("/settlement", pagination, filters)

    def transactions(self, settlement_id, pagination=10, **filters):
        """
        Gets the transactions that make up a payout

        args:
        pagination -- Count of data to return per call
        filters -- page (Optional)
        """
        return self._list(self._path("/settlement/{}/transactions", settlement_id), pagination, filters)
