from .baseapi import BaseAPI


class Subscription(BaseAPI):
    def create(self, customer, plan, authorization=None, start_date=None):
        """
        Puts a customer on a plan. They must have paid before, so that there is a card to charge

        args:
        customer -- Customer's email address or code
        plan -- Plan code
        authorization -- which saved card to charge (Optional, the default is the latest)
        start_date -- date of the first charge, such as "2017-05-16T00:30:13+01:00" (Optional)
        """
        return self._send("POST", "/subscription", {"customer": customer, "plan": plan}, {
            "authorization": authorization,
            "start_date": start_date,
        })

    def getall(self, pagination=10, **filters):
        """
        Gets all subscriptions

        args:
        pagination -- Count of data to return per call
        filters -- page, customer (id), plan (id), start_date, end_date (Optional)
        """
        return self._list("/subscription", pagination, filters)

    def getone(self, id_or_code):
        """
        Gets one subscription. data["email_token"] is the token that enable and disable need
        """
        return self._get(self._path("/subscription/{}", id_or_code))

    def enable(self, code, token):
        """
        Starts a subscription again

        args:
        code -- Subscription code
        token -- Email token of the subscription
        """
        return self._send("POST", "/subscription/enable", {"code": code, "token": token})

    def disable(self, code, token):
        """
        Stops a subscription

        args:
        code -- Subscription code
        token -- Email token of the subscription
        """
        return self._send("POST", "/subscription/disable", {"code": code, "token": token})

    def manage_link(self, code):
        """
        Makes a link where the customer can change their card or cancel. It is in data["link"]
        """
        return self._get(self._path("/subscription/{}/manage/link", code))

    def send_manage_email(self, code):
        """
        Emails the customer a link where they can change their card or cancel
        """
        return self._send("POST", self._path("/subscription/{}/manage/email", code))
