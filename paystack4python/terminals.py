from . import utils
from .baseapi import BaseAPI


class Terminal(BaseAPI):
    """
    Paystack card machines
    """

    def send_event(self, terminal_id, type, action, data):
        """
        Tells a terminal to do something

        args:
        type -- "invoice" or "transaction"
        action -- "process" or "view" for an invoice, "process" or "print" for a transaction
        data -- {"id": invoice_id, "reference": offline_reference} or {"id": transaction_id}
        """
        return self._send("POST", self._path("/terminal/{}/event", terminal_id), {
            "type": type,
            "action": action,
            "data": data,
        })

    def event_status(self, terminal_id, event_id):
        """
        Checks whether an event reached the terminal
        """
        return self._get(self._path("/terminal/{}/event/{}", terminal_id, event_id))

    def status(self, terminal_id):
        """
        Checks whether a terminal is online and free, before sending it an event
        """
        return self._get(self._path("/terminal/{}/presence", terminal_id))

    def getall(self, pagination=10, **filters):
        """
        Gets all terminals

        args:
        pagination -- Count of data to return per call
        filters -- next, previous (Optional)
        """
        return self._list("/terminal", pagination, filters)

    def getone(self, terminal_id):
        """
        Gets one terminal
        """
        return self._get(self._path("/terminal/{}", terminal_id))

    def update(self, terminal_id, name=None, address=None):
        """
        Changes the name or address of a terminal
        """
        return self._send("PUT", self._path("/terminal/{}", terminal_id), options={"name": name, "address": address})

    def commission(self, serial_number):
        """
        Links a terminal to your integration
        """
        return self._send("POST", "/terminal/commission_device", {"serial_number": serial_number})

    def decommission(self, serial_number):
        """
        Unlinks a terminal from your integration
        """
        return self._send("POST", "/terminal/decommission_device", {"serial_number": serial_number})


class VirtualTerminal(BaseAPI):
    """
    Pages for taking payments in person without a card machine
    """

    def create(self, name, destinations, metadata=None, **options):
        """
        Creates a virtual terminal

        args:
        destinations -- who to tell about payments on WhatsApp: a list of dicts of target (phone
                        number) and name
        metadata -- a list of custom fields, or a dict to send as it is (Optional)
        options -- currency, custom_fields, split_code (Optional)
        """
        options["metadata"] = utils.encode_metadata(metadata)
        return self._send("POST", "/virtual_terminal", {"name": name, "destinations": destinations}, options)

    def update(self, code, name):
        """
        Changes the name of a virtual terminal
        """
        return self._send("PUT", self._path("/virtual_terminal/{}", code), {"name": name})

    def getall(self, pagination=10, **filters):
        """
        Gets all virtual terminals

        args:
        pagination -- Count of data to return per call
        filters -- status ("active" or "inactive"), search, next, previous (Optional)
        """
        return self._list("/virtual_terminal", pagination, filters)

    def getone(self, code):
        """
        Gets one virtual terminal
        """
        return self._get(self._path("/virtual_terminal/{}", code))

    def deactivate(self, code):
        """
        Closes a virtual terminal
        """
        return self._send("PUT", self._path("/virtual_terminal/{}/deactivate", code))

    def assign_destinations(self, code, destinations):
        """
        Adds people to tell about payments

        args:
        destinations -- a list of dicts of target (phone number) and name
        """
        return self._send("POST", self._path("/virtual_terminal/{}/destination/assign", code), {
            "destinations": destinations,
        })

    def unassign_destinations(self, code, targets):
        """
        Stops telling people about payments

        args:
        targets -- a list of phone numbers
        """
        return self._send("POST", self._path("/virtual_terminal/{}/destination/unassign", code), {"targets": targets})

    def add_split(self, code, split_code):
        """
        Shares the payments with a split
        """
        return self._send("PUT", self._path("/virtual_terminal/{}/split_code", code), {"split_code": split_code})

    def remove_split(self, code, split_code):
        """
        Stops sharing the payments with a split
        """
        return self._send("DELETE", self._path("/virtual_terminal/{}/split_code", code), {"split_code": split_code})
