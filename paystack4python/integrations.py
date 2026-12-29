"""Settings of your Paystack integration."""

from .baseapi import BaseAPI


class Integration(BaseAPI):
    def payment_session_timeout(self):
        """
        Gets how long a customer has to pay, in seconds
        """
        return self._get("/integration/payment_session_timeout")

    def update_payment_session_timeout(self, timeout):
        """
        Changes how long a customer has to pay

        args:
        timeout -- in seconds, or 0 for no limit
        """
        return self._send("PUT", "/integration/payment_session_timeout", {"timeout": timeout})


class ApplePay(BaseAPI):
    def register_domain(self, domain):
        """
        Allows Apple Pay on one of your domains
        """
        return self._send("POST", "/apple-pay/domain", {"domainName": domain})

    def domains(self, **filters):
        """
        Gets the domains that allow Apple Pay

        args:
        filters -- use_cursor, next, previous (Optional)
        """
        return self._get("/apple-pay/domain", filters)

    def unregister_domain(self, domain):
        """
        Stops Apple Pay on a domain
        """
        return self._send("DELETE", "/apple-pay/domain", {"domainName": domain})


class WebhookEndpoint(BaseAPI):
    """
    The addresses that Paystack sends events to. Check each event with verify_signature()
    """

    def available_events(self):
        """
        Gets the events that an endpoint can receive, by category
        """
        return self._get("/integration/webhooks/events-catalog")

    def create(self, name, url, events):
        """
        Adds an endpoint

        args:
        url -- a public https address
        events -- a list such as ["charge.success"], or ["*"] for every event there is today
        """
        return self._send("POST", "/integration/webhooks/endpoints", {"name": name, "url": url, "events": events})

    def update(self, code, name=None, url=None, events=None, enabled=None):
        """
        Changes an endpoint. Only what is given changes, but events replaces the whole list
        """
        return self._send("PATCH", self._path("/integration/webhooks/endpoints/{}", code), options={
            "name": name,
            "url": url,
            "events": events,
            "enabled": enabled,
        })

    def getall(self, pagination=10, next=None, previous=None):
        """
        Gets all endpoints

        args:
        pagination -- Count of data to return per call, up to 50
        next, previous -- a cursor from the meta of an earlier reply (Optional)
        """
        return self._get("/integration/webhooks/endpoints", {"limit": pagination, "next": next, "previous": previous})

    def getone(self, code):
        """
        Gets one endpoint, with its events
        """
        return self._get(self._path("/integration/webhooks/endpoints/{}", code))

    def delete(self, code):
        """
        Deletes an endpoint
        """
        return self._send("DELETE", self._path("/integration/webhooks/endpoints/{}", code))

    def ping(self, code):
        """
        Sends a test event. It worked if data["ok"] is True
        """
        return self._send("POST", self._path("/integration/webhooks/endpoints/{}/ping", code))


class WebhookEvent(BaseAPI):
    """
    The events that Paystack has sent you
    """

    def getall(self, pagination=10, **filters):
        """
        Gets the events that were sent

        args:
        pagination -- Count of data to return per call
        filters -- category, event_type, status ("Delivered", "Pending" or "Failed"),
                   webhook_url_code, category_row_id, start_date, end_date, next, previous (Optional)
        """
        filters["limit"] = pagination
        return self._list("/integration/webhooks/events", None, filters)

    def getone(self, event_id):
        """
        Gets one event, with what was sent and what your server answered
        """
        return self._get(self._path("/integration/webhooks/events/{}", event_id))

    def lookup(self, transaction_or_event_id):
        """
        Finds an event by its own id, or by the transaction id (not the transaction reference)
        """
        return self._get("/integration/webhooks/events/lookup", {"reference": transaction_or_event_id})

    def resend(self, event_ids):
        """
        Sends events again

        args:
        event_ids -- a list of up to 100 event ids
        """
        return self._send("POST", "/integration/webhooks/events/resend", {"ids": event_ids})

    def resend_matching(self, preview=True, start_date=None, end_date=None, **filters):
        """
        Sends every event that matches again. With preview, it only counts them in data["count"]

        args:
        preview -- False to really send them
        filters -- category, event_type, status, category_row_id (Optional)
        """
        filters.update({"from": start_date, "to": end_date})
        filters = {name: value for name, value in filters.items() if value is not None}
        path = "/integration/webhooks/events/resend-matching" + ("?preview=true" if preview else "")
        return self._send("POST", path, {"filters": filters})
