from . import utils
from .baseapi import BaseAPI


class Dispute(BaseAPI):
    def getall(self, pagination=10, **filters):
        """
        Gets all disputes

        args:
        pagination -- Count of data to return per call
        filters -- page, transaction (id), start_date, end_date, status
                   ("awaiting-merchant-feedback", "awaiting-bank-feedback", "pending" or
                   "resolved"), or use_cursor, next and previous (Optional)
        """
        return self._list("/dispute", pagination, filters)

    def getone(self, dispute_id):
        """
        Gets one dispute
        """
        return self._get(self._path("/dispute/{}", dispute_id))

    def for_transaction(self, transaction_id):
        """
        Gets the dispute about a transaction
        """
        return self._get(self._path("/dispute/transaction/{}", transaction_id))

    def update(self, dispute_id, refund_amount, uploaded_filename=None):
        """
        Changes the amount to refund, or adds a file

        args:
        refund_amount -- in the smallest unit of the currency
        uploaded_filename -- the name that upload_url() returned (Optional)
        """
        return self._send("PUT", self._path("/dispute/{}", dispute_id), {
            "refund_amount": utils.validate_amount(refund_amount),
        }, {"uploaded_filename": uploaded_filename})

    def add_evidence(self, dispute_id, customer_email, customer_name, customer_phone, service_details,
                     delivery_address=None, delivery_date=None):
        """
        Says what the customer got. data["id"] is the evidence id for resolve()

        args:
        delivery_date -- such as "2025-09-21" (Optional)
        """
        return self._send("POST", self._path("/dispute/{}/evidence", dispute_id), {
            "customer_email": customer_email,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "service_details": service_details,
        }, {"delivery_address": delivery_address, "delivery_date": delivery_date})

    def upload_url(self, dispute_id, upload_filename):
        """
        Gets an address to upload a file to. PUT the file to data["signedUrl"], then give
        data["fileName"] to update() or resolve()

        args:
        upload_filename -- the name of the file, with its extension
        """
        return self._get(self._path("/dispute/{}/upload_url", dispute_id), {"upload_filename": upload_filename})

    def resolve(self, dispute_id, resolution, message, refund_amount, uploaded_filename, evidence=None):
        """
        Answers a dispute

        args:
        resolution -- "merchant-accepted" to refund the customer, or "declined"
        message -- the reason
        refund_amount -- in the smallest unit of the currency
        uploaded_filename -- the name that upload_url() returned
        evidence -- the id that add_evidence() returned, for fraud claims (Optional)
        """
        return self._send("PUT", self._path("/dispute/{}/resolve", dispute_id), {
            "resolution": resolution,
            "message": message,
            "refund_amount": utils.validate_amount(refund_amount),
            "uploaded_filename": uploaded_filename,
        }, {"evidence": evidence})

    def export(self, **filters):
        """
        Makes a file of disputes to download

        args:
        filters -- start_date, end_date, transaction, status, page (Optional)
        """
        return self._list("/dispute/export", None, filters)
