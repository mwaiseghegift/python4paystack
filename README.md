# Paystack4Python

A Python client library for the [Paystack API](https://paystack.com/docs/api/). This package provides convenient access to Paystack's payment services, allowing you to manage customers, transactions, plans, and more from your Python applications.

## Features

- Easy integration with Paystack's RESTful API
- Covers the whole Paystack API: payments, subscriptions, transfers, refunds, disputes, terminals and more
- Check webhook signatures
- Error handling and utility functions
- Pythonic interface for common Paystack operations

## Installation

Install via pip:

```bash
pip install paystack4python
```

Or clone this repository and install locally:

```bash
git clone https://github.com/mwaiseghegift/paystack4python.git
cd paystack4python
pip install .
```

## Usage

Each class takes your secret key. Leave it out to read the `PAYSTACK_AUTHORIZATION_KEY` environment variable instead.

```python
from paystack4python import Customer, Plan, Transaction

transactions = Transaction("sk_test_xxx")
customers = Customer("sk_test_xxx", timeout=10)  # seconds, 30 by default
```

Every call returns the HTTP status code, whether the request worked, Paystack's message, and the data:

```python
status_code, ok, message, data = customers.create(email="user@example.com", first_name="Jane")
```

The result also has details that are not in those four values:

```python
result = customers.getall(pagination=50, use_cursor=True)
result.data                 # the same as the fourth value
result.meta                 # page details, such as the "next" cursor
result.error_code           # after an error, such as "missing_params"
result.retry_after          # seconds to wait after a 429 (too many requests)

next_page = customers.getall(pagination=50, use_cursor=True, next=result.meta["next"])
```

### What is covered

| Class | For |
| --- | --- |
| `Transaction` | Checkout payments, charging saved cards, partial debits, exports |
| `Charge` | Charging without the checkout page: M-PESA and other mobile money, bank, USSD, QR |
| `BulkCharge` | Charging many saved cards at once |
| `Preauthorization`, `CapitecPay` | Card holds and Capitec Pay, in South Africa |
| `Customer`, `DirectDebit` | Customers, identity checks, saved cards and direct debit mandates |
| `DedicatedAccount` | Bank account numbers for customers, in Nigeria and Ghana |
| `Plan`, `Subscription` | Recurring payments |
| `Subaccount`, `Split` | Sharing payments with others |
| `TransferRecipient`, `Transfer` | Sending money, your balance and its ledger |
| `Refund`, `Dispute`, `Settlement` | Refunds, chargebacks and payouts |
| `PaymentRequest` | Invoices |
| `Page`, `Product`, `Storefront`, `Order` | Selling on Paystack's own pages |
| `Terminal`, `VirtualTerminal` | Payments in person |
| `Bank` | Banks, account and card lookups, countries and states |
| `Integration`, `ApplePay`, `WebhookEndpoint`, `WebhookEvent` | Settings, Apple Pay domains and webhooks |

`help(Transfer)` lists the methods of a class and what each one takes. Every `getall` takes `pagination` (10 by default),
and most take `page`, `start_date` and `end_date`. Optional fields that Paystack adds later can be passed by name to
methods that take `**options`.

### Taking a payment

Amounts are in the smallest unit of the currency, so KES 50 is `5000`.

```python
status_code, ok, message, data = transactions.initialize(
    email="user@example.com",
    amount=5000,
    currency="KES",
    reference="order-1001",
    channel=["card", "mobile_money"],
    callback_url="https://example.com/paid",
    metadata={"cancel_action": "https://example.com/cancelled"},
)
if ok:
    checkout_page = data["authorization_url"]  # send the customer here
```

`metadata` can be a dict, which is sent as it is, or a list of custom fields to show on the dashboard.

When the customer comes back, or a webhook arrives, ask Paystack what happened. `ok` only says that the check worked, so
look at the payment itself:

```python
status_code, ok, message, data = transactions.verify("order-1001")
paid = ok and data["status"] == "success" and data["amount"] == 5000 and data["currency"] == "KES"
```

### Asking for an M-PESA payment

```python
from paystack4python import Charge

charges = Charge("sk_test_xxx")
status_code, ok, message, data = charges.create(
    email="user@example.com",
    amount=5000,
    currency="KES",
    mobile_money={"phone": "+254700000000", "provider": "mpesa"},
)
```

The customer gets a prompt on their phone. Wait for the `charge.success` webhook, or use `transactions.verify()`.

### Sending money

```python
from paystack4python import Transfer, TransferRecipient

recipient = TransferRecipient("sk_test_xxx").create(
    "mobile_money", "Jane Doe", account_number="0700000000", bank_code="MPESA", currency="KES"
)
transfers = Transfer("sk_test_xxx")
result = transfers.create(
    recipient.data["recipient_code"], amount=5000, reference="payout-2026-000001", currency="KES"
)
```

Always send your own `reference`. If the connection is lost, check with `transfers.verify()` or try again with the same
reference: a new one could send the money twice.

### Refunding a payment

```python
from paystack4python import Refund

Refund("sk_test_xxx").create("order-1001", amount=2000, reference="refund-order-1001")
```

### Checking a webhook

Pass the raw request body, as bytes, before any JSON parsing. Answer 401 if the check fails. This is a Django example:

```python
from paystack4python import verify_legacy_signature, verify_signature

# Signed with the webhook signing secret from the dashboard
genuine = verify_signature(request.body, request.headers.get("Paystack-Signature"), "whsec_xxx")

# Older integrations: signed with the secret key
genuine = verify_legacy_signature(request.body, request.headers.get("x-paystack-signature"), "sk_test_xxx")
```

Paystack can send an event more than once, so make sure that handling it twice does no harm.

## Error Handling

A refusal from Paystack is not an exception: `ok` is `False` and `message` says why. These exceptions are in
`paystack4python.errors`, and all of them are a `PyPaystackError`:

| Exception | When |
| --- | --- |
| `PaystackConnectionError` | Paystack could not be reached or took too long. Use `verify()` before trying a payment again. |
| `MissingAuthKeyError` | No secret key was given. |
| `InvalidDataError` | The amount, email, plan interval or id is not valid. |

## Testing

```bash
python -m unittest discover tests/
```

## Contributing

Contributions are welcome! Please open issues or submit pull requests for bug fixes, features, or improvements.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/YourFeature`)
5. Open a pull request

## License

This project is licensed under the MIT License. See the `LICENCE` file for details.
