from .baseapi import BaseAPI
from . import utils

 
class Plan(BaseAPI):

    def create(self, name, amount, interval, description=None, \
                send_invoices=False, send_sms=False, hosted_page=False, hosted_page_url=None, hosted_page_summary=None, currency=None, invoice_limit=None):
        """
        Creates a new plan. Returns the plan details created

        args:
        name -- Name of the plan to create
        amount -- Amount to attach to this plan
        interval -- 'hourly', 'daily', 'weekly', 'monthly', 'quarterly', 'biannually', 'annually'
        description -- Plan Description (optional)
        invoice_limit -- how many times to charge each subscriber (optional)
        
        """
        interval = utils.validate_interval(interval)
        amount = utils.validate_amount(amount)

        url = self._url("/plan/")
        payload = {
                "name": name,
                "amount": amount,
                "interval": interval,
                "currency": currency,
                "send_sms": send_sms,
                "description": description,
                "hosted_page": hosted_page,
                "send_invoices": send_invoices,
                "hosted_page_url": hosted_page_url,
                "hosted_page_summary": hosted_page_summary,
                }
        if invoice_limit is not None:
            payload.update({"invoice_limit": invoice_limit})
        return self._handle_request('POST', url, payload)


    def update(self, plan_id, name, amount, interval, description=None, \
                send_invoices=False, send_sms=False, hosted_page=False, hosted_page_url=None, hosted_page_summary=None, currency=None, invoice_limit=None,
                update_existing_subscriptions=None):
        """
        Updates an existing plan given a plan id. Returns the plan details updated.
        
        args:
        plan_id -- Plan Id to update
        name -- New plan name
        amount -- New Amount to attach to this plan
        interval -- 'hourly', 'daily', 'weekly', 'monthly', 'quarterly', 'biannually', 'annually'
        description -- Plan Description (optional)
        invoice_limit -- how many times to charge each subscriber (optional)
        update_existing_subscriptions -- False to change new subscriptions only (optional, True by default)
        """
        interval = utils.validate_interval(interval)
        amount = utils.validate_amount(amount)
        
        url = self._url("/plan/{}/".format(plan_id))
        payload = {
                "name": name,
                "amount": amount,
                "interval": interval,
                "currency": currency,
                "send_sms": send_sms,
                "description": description,
                "hosted_page": hosted_page,
                "send_invoices": send_invoices,
                "hosted_page_url": hosted_page_url,
                "hosted_page_summary": hosted_page_summary,
                }
        if invoice_limit is not None:
            payload.update({"invoice_limit": invoice_limit})
        if update_existing_subscriptions is not None:
            payload.update({"update_existing_subscriptions": update_existing_subscriptions})
        return self._handle_request('PUT', url, payload)


    def getall(self, pagination=10, **filters):
        """
        Gets all plans

        args:
        pagination -- Count of data to return per call
        filters -- page, status, interval, amount (optional)
        """
        return self._list("/plan", pagination, filters)


    def getone(self, plan_id):
        """
        Gets one plan with the given plan id or code
        Requires: plan_id
        """
        return self._get(self._path("/plan/{}", plan_id))
