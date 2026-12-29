import os
import requests
import json
from collections import namedtuple
from urllib.parse import quote, urlencode
from paystack4python import version
from .errors import *


class Reply(namedtuple("Reply", "status_code ok message data")):
    """
    What every call returns. It is a tuple of status code, status(bool), message, data, and
    also has:

    meta -- page details, such as the "next" cursor or "pageCount". After an error, it may
            hold a "nextStep" hint
    error_type -- "api_error", "validation_error" or "processor_error" after an error
    error_code -- Paystack's code for the error, such as "missing_params"
    retry_after -- the x-ratelimit-reset header, in seconds, after a 429 (too many requests)
    """
    meta = None
    error_type = None
    error_code = None
    retry_after = None


class BaseAPI(object):
    """
    Base class for the pypaystack python API wrapper for paystack
    Not to be instantiated directly.
    """

    _CONTENT_TYPE = "application/json"
    _BASE_END_POINT = "https://api.paystack.co"
    _TIMEOUT_SECONDS = 30
    _UNREADABLE = "Paystack sent a reply that could not be read"

    def __init__(self, authorization_key=None, timeout=None):
        self._timeout = timeout or self._TIMEOUT_SECONDS
        if authorization_key:
            self._PAYSTACK_AUTHORIZATION_KEY = authorization_key
        else:
            self._PAYSTACK_AUTHORIZATION_KEY = os.getenv('PAYSTACK_AUTHORIZATION_KEY', None)
        if not self._PAYSTACK_AUTHORIZATION_KEY:
            raise MissingAuthKeyError("Missing Authorization key argument or env variable")

    def _url(self, path):
        return self._BASE_END_POINT + path

    def _headers(self):
        return {
            "Content-Type": self._CONTENT_TYPE,
            "Authorization": "Bearer " + self._PAYSTACK_AUTHORIZATION_KEY,
            "user-agent": "pyPaystack-{}".format(version.__version__)
        }

    def _path(self, path, *parts):
        """Puts ids, codes and references into a path, so that none of them can change the address"""
        parts = [str(part) if part is not None else "" for part in parts]
        if any(part in ("", ".", "..") for part in parts):
            raise InvalidDataError("An id, code or reference is required")
        return path.format(*[quote(part, safe="") for part in parts])

    def _get(self, path, query=None):
        """GET request. Leaves out the query parameters that are None"""
        query = {
            name: str(value).lower() if isinstance(value, bool) else value
            for name, value in (query or {}).items() if value is not None
        }
        return self._handle_request("GET", self._url(path) + ("?" + urlencode(query) if query else ""))

    def _list(self, path, pagination, filters):
        """GET request for a list. start_date and end_date are sent as from and to"""
        names = {"start_date": "from", "end_date": "to"}
        query = {"perPage": pagination}
        query.update((names.get(name, name), value) for name, value in filters.items())
        return self._get(path, query)

    def _send(self, method, path, payload=None, options=None):
        """Request with a JSON body. Leaves out the optional fields that are None"""
        body = dict(payload or {})
        body.update((name, value) for name, value in (options or {}).items() if value is not None)
        return self._handle_request(method, self._url(path), body)

    def _parse_json(self, response_obj):
        """
        This function takes in every json response sent back by the
        server and trys to get out the important return variables

        Returns a Reply of status code, status(bool), message, data
        """
        body = self._read_body(response_obj)
        if body is None:
            return Reply(response_obj.status_code, False, self._UNREADABLE, None)
        return self._reply(response_obj, body, body.get('status'), body.get('message'), body.get('data'))

    @staticmethod
    def _reply(response_obj, body, ok, message, data):
        reply = Reply(response_obj.status_code, ok, message, data)
        reply.meta = body.get('meta')
        if not ok:
            reply.error_type = body.get('type')
            reply.error_code = body.get('code')
        reset = response_obj.headers.get('x-ratelimit-reset', '')
        if response_obj.status_code == 429 and reset.isdigit():
            reply.retry_after = int(reset)
        return reply

    @staticmethod
    def _read_body(response_obj):
        """Returns the reply as a dict, or None if it is not one, such as an HTML error page"""
        try:
            body = response_obj.json()
        except ValueError:
            return None
        return body if isinstance(body, dict) else None

    def _handle_request(self, method, url, data=None):

        """
        Generic function to handle all API url calls
        Returns a Reply, which is a tuple of status code, status(bool), message, data

        Raises PaystackConnectionError if Paystack cannot be reached or takes too long. The
        request may still have gone through, so check with verify() before trying again
        """
        method_map = {
            'GET': requests.get,
            'POST': requests.post,
            'PUT': requests.put,
            'PATCH': requests.patch,
            'DELETE': requests.delete
        }

        payload = json.dumps(data) if data else data
        request = method_map.get(method)

        if not request:
            raise InvalidMethodError("Request method not recognised or implemented")

        try:
            response = request(url, headers=self._headers(), data=payload, timeout=self._timeout, verify=True)
        except requests.RequestException as exc:
            raise PaystackConnectionError("Could not reach Paystack: {}".format(type(exc).__name__)) from exc
        if response.status_code == 404:
            return self._reply(
                response, self._read_body(response) or {}, False, "The object request cannot be found", None
            )

        if 200 <= response.status_code < 300:
            return self._parse_json(response)
        else:
            body = self._read_body(response)
            if body is None:
                return Reply(response.status_code, False, self._UNREADABLE, None)
            return self._reply(response, body, body.get('status'), body.get('message'), body.get('errors'))
