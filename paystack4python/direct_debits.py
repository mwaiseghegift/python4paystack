from .baseapi import BaseAPI


class DirectDebit(BaseAPI):
    """
    Mandates of all customers. The Customer class has the calls for one customer
    """

    def activation_charge(self, customer_ids):
        """
        Tries again to take the small charge that activates each pending mandate

        args:
        customer_ids -- a list of customer ids
        """
        return self._send("PUT", "/directdebit/activation-charge", {"customer_ids": customer_ids})

    def mandates(self, pagination=10, status=None, cursor=None):
        """
        Gets the direct debit mandates

        args:
        pagination -- Count of data to return per call
        status -- "pending", "active" or "revoked" (Optional)
        cursor -- the next cursor from the meta of an earlier reply (Optional)
        """
        return self._get("/directdebit/mandate-authorizations", {
            "per_page": pagination,
            "status": status,
            "cursor": cursor,
        })
