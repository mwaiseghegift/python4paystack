import hashlib
import hmac
import unittest

from paystack4python import verify_legacy_signature, verify_signature

SECRET = "whsec_abc"
BODY = b'{"event": "charge.success", "amount": 1.50}'
NOW = 1760270400


def sign(secret, message):
    return hmac.new(secret.encode(), message, hashlib.sha512).hexdigest()


def header(secret=SECRET, body=BODY, sent_at=NOW):
    return "t={},v1=whk_1:{}".format(sent_at, sign(secret, str(sent_at).encode() + b"." + body))


class SignatureTests(unittest.TestCase):
    def check(self, value, body=BODY, secret=SECRET, now=NOW):
        return verify_signature(body, value, secret, now=now)

    def test_a_genuine_event(self):
        self.assertTrue(self.check(header()))
        self.assertTrue(self.check(header().replace(",", ", ") + ",v2=new"))

    def test_a_changed_event_or_another_secret(self):
        self.assertFalse(self.check(header(), body=BODY + b" "))
        self.assertFalse(self.check(header("whsec_other")))
        self.assertFalse(self.check(header().replace("t={}".format(NOW), "t={}".format(NOW + 1))))

    def test_either_signature_works_while_secrets_overlap(self):
        old = header("whsec_old")
        self.assertTrue(self.check(old + "," + header().split(",")[1]))
        self.assertTrue(self.check(header() + "," + old.split(",")[1]))

    def test_old_and_future_events(self):
        for age, genuine in ((300, True), (-300, True), (301, False), (-301, False)):
            with self.subTest(age=age):
                self.assertEqual(self.check(header(sent_at=NOW - age)), genuine)
        self.assertFalse(verify_signature(BODY, header(), SECRET))

    def test_headers_that_make_no_sense(self):
        signature = header().split(",")[1]
        for value in (None, "", "t=", "v1", signature, "t=abc," + signature, "t=" + "9" * 5000 + "," + signature,
                      "t={},{}".format(NOW, header()), "t={}".format(NOW), "t={},v1=whk_1:\u00e9".format(NOW),
                      header().upper()):
            with self.subTest(value=str(value)[:40]):
                self.assertFalse(self.check(value))

    def test_no_secret_never_passes(self):
        for secret in ("", None):
            self.assertFalse(self.check(header(""), secret=secret))
            self.assertFalse(verify_legacy_signature(BODY, sign("", BODY), secret))


class LegacySignatureTests(unittest.TestCase):
    def test_signed_with_the_secret_key(self):
        self.assertTrue(verify_legacy_signature(BODY, sign("sk_test_x", BODY), "sk_test_x"))
        for value in (None, "", "\u00e9", sign("sk_test_y", BODY), sign("sk_test_x", BODY + b" ")):
            self.assertFalse(verify_legacy_signature(BODY, value, "sk_test_x"))


if __name__ == '__main__':
    unittest.main()
