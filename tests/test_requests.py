"""What is sent to Paystack, and what callers get back."""

import json
import unittest
from unittest.mock import patch

import requests

from paystack4python import Transaction
from paystack4python.errors import InvalidDataError, PaystackConnectionError, PyPaystackError


def reply(status_code, body):
    response = requests.Response()
    response.status_code = status_code
    response._content = body if isinstance(body, bytes) else json.dumps(body).encode()
    return response


class RequestTestCase(unittest.TestCase):
    def setUp(self):
        self.transactions = Transaction("sk_test_xxx")
        self.answer = reply(200, {"status": True, "message": "ok", "data": {"reference": "r1"}})
        self.sent = []
        for method in ("get", "post"):
            patcher = patch("paystack4python.baseapi.requests." + method, self.respond)
            patcher.start()
            self.addCleanup(patcher.stop)

    def respond(self, url, **kwargs):
        self.sent.append((url, kwargs))
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def sent_body(self):
        return json.loads(self.sent[-1][1]["data"])


class InitializeTests(RequestTestCase):
    def test_sends_only_what_was_given(self):
        result = self.transactions.initialize("a@b.c", 5000)
        self.assertEqual(result, (200, True, "ok", {"reference": "r1"}))
        self.assertEqual(self.sent[0][0], "https://api.paystack.co/transaction/initialize")
        self.assertEqual(self.sent[0][1]["headers"]["Authorization"], "Bearer sk_test_xxx")
        self.assertEqual(self.sent_body(), {"email": "a@b.c", "amount": 5000})

    def test_sends_every_option(self):
        self.transactions.initialize(
            "a@b.c", 5000, plan="PLN_1", reference="r1", channel=["card", "mobile_money"],
            metadata={"cancel_action": "https://example.com/no"}, currency="KES", callback_url="https://example.com/paid",
        )
        body = self.sent_body()
        self.assertEqual(json.loads(body.pop("metadata")), {"cancel_action": "https://example.com/no"})
        self.assertEqual(body, {
            "email": "a@b.c", "amount": 5000, "plan": "PLN_1", "reference": "r1", "currency": "KES",
            "channels": ["card", "mobile_money"], "callback_url": "https://example.com/paid",
        })

    def test_a_metadata_list_becomes_custom_fields(self):
        fields = [{"display_name": "Order", "variable_name": "order", "value": "1001"}]
        self.transactions.initialize("a@b.c", 5000, metadata=fields)
        self.assertEqual(self.sent_body()["amount"], 5000)
        self.assertEqual(json.loads(self.sent_body()["metadata"]), {"custom_fields": fields})
        self.transactions.charge("a@b.c", "AUTH_1", 5000, metadata=fields)
        self.assertEqual(json.loads(self.sent_body()["metadata"]), {"custom_fields": fields})

    def test_needs_an_email(self):
        with self.assertRaises(InvalidDataError):
            self.transactions.initialize("", 5000)
        self.assertEqual(self.sent, [])


class VerifyTests(RequestTestCase):
    def test_a_reference_cannot_change_the_address(self):
        self.transactions.verify("../customer?x=1")
        self.assertEqual(self.sent[0][0], "https://api.paystack.co/transaction/verify/..%2Fcustomer%3Fx%3D1")


class FailureTests(RequestTestCase):
    def test_a_refusal_gives_the_reason(self):
        self.answer = reply(401, {"status": False, "message": "Invalid key"})
        self.assertEqual(self.transactions.verify("r1"), (401, False, "Invalid key", None))

    def test_a_reply_that_is_not_json_is_a_refusal(self):
        for status_code in (200, 502):
            for body in (b"<html>Bad gateway</html>", b"", b"[]"):
                with self.subTest(status_code=status_code, body=body):
                    self.answer = reply(status_code, body)
                    code, ok, message, data = self.transactions.verify("r1")
                    self.assertEqual((code, ok, data), (status_code, False, None))
                    self.assertIn("could not be read", message)

    def test_a_lost_connection_has_its_own_error(self):
        for reason in (requests.ConnectionError("sk_test_xxx"), requests.ReadTimeout("slow")):
            self.answer = reason
            with self.assertRaises(PaystackConnectionError) as caught:
                self.transactions.verify("r1")
            self.assertIsInstance(caught.exception, PyPaystackError)
            self.assertIsInstance(caught.exception, requests.RequestException)
            self.assertNotIn("sk_test_xxx", str(caught.exception))

    def test_requests_have_a_time_limit(self):
        self.transactions.verify("r1")
        self.assertEqual(self.sent[-1][1]["timeout"], 30)
        Transaction("sk_test_xxx", timeout=5).verify("r1")
        self.assertEqual(self.sent[-1][1]["timeout"], 5)


if __name__ == '__main__':
    unittest.main()
