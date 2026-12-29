"""The exact request that each method sends."""

import copy
import inspect
import json
import pickle
import unittest
from unittest.mock import patch

import requests

import paystack4python
from paystack4python import *  # noqa: F401,F403
from paystack4python.baseapi import BaseAPI
from paystack4python.errors import InvalidDataError
from paystack4python.utils import validate_interval

BASE = "https://api.paystack.co"
DATES = {"start_date": "2026-01-01", "end_date": "2026-01-31"}
FROM_TO = "&from=2026-01-01&to=2026-01-31"
HOOKS = "/integration/webhooks"

# class, method, arguments, named arguments, request, body
CALLS = [
    (Transaction, "initialize", ["a@b.c", 50], {"split_code": "SPL_1", "bearer": None}, "POST /transaction/initialize",
     {"email": "a@b.c", "amount": 50, "split_code": "SPL_1"}),
    (Transaction, "charge", ["a@b.c", "AUTH_1", 50], {"currency": "KES", "queue": True},
     "POST /transaction/charge_authorization",
     {"email": "a@b.c", "authorization_code": "AUTH_1", "amount": 50, "currency": "KES", "queue": True}),
    (Transaction, "partial_debit", ["a@b.c", "AUTH_1", 50, "NGN"], {"at_least": 20}, "POST /transaction/partial_debit",
     {"email": "a@b.c", "authorization_code": "AUTH_1", "amount": 50, "currency": "NGN", "at_least": 20}),
    (Transaction, "getall", ["2026-01-01", "2026-01-31", "success"], {"page": 2, "customer": 7},
     "GET /transaction?perPage=10&page=2&customer=7" + FROM_TO + "&status=success", None),
    (Transaction, "getone", [7], {}, "GET /transaction/7", None),
    (Transaction, "timeline", ["r1"], {}, "GET /transaction/timeline/r1", None),
    (Transaction, "totals", [], {}, "GET /transaction/totals", None),
    (Transaction, "export", [], {"settled": True, **DATES}, "GET /transaction/export?settled=true" + FROM_TO, None),
    (Transaction, "verify", ["r1"], {}, "GET /transaction/verify/r1", None),
    (Transaction, "fetch_transfer_banks", [], {}, "GET /bank", None),
    (Transaction, "create_transfer_customer", ["058", "01", "Jane"], {}, "POST /transferrecipient",
     {"type": "nuban", "currency": "NGN", "bank_code": "058", "account_number": "01", "name": "Jane"}),
    (Transaction, "transfer", ["RCP_1", 50, "Pay"], {}, "POST /transfer",
     {"source": "balance", "recipient": "RCP_1", "amount": 50, "reason": "Pay", "currency": "NGN"}),

    (Charge, "create", ["a@b.c", 50], {"mobile_money": {"phone": "+254", "provider": "mpesa"}, "currency": "KES"},
     "POST /charge", {"email": "a@b.c", "amount": 50, "currency": "KES",
                      "mobile_money": {"phone": "+254", "provider": "mpesa"}}),
    (Charge, "submit_pin", ["1234", "r1"], {}, "POST /charge/submit_pin", {"pin": "1234", "reference": "r1"}),
    (Charge, "submit_otp", ["1234", "r1"], {}, "POST /charge/submit_otp", {"otp": "1234", "reference": "r1"}),
    (Charge, "submit_phone", ["07", "r1"], {}, "POST /charge/submit_phone", {"phone": "07", "reference": "r1"}),
    (Charge, "submit_birthday", ["2016-09-21", "r1"], {}, "POST /charge/submit_birthday",
     {"birthday": "2016-09-21", "reference": "r1"}),
    (Charge, "submit_address", ["1 St", "Town", "PA", "18360", "r1"], {}, "POST /charge/submit_address",
     {"address": "1 St", "city": "Town", "state": "PA", "zip_code": "18360", "reference": "r1"}),
    (Charge, "check", ["r1"], {}, "GET /charge/r1", None),

    (BulkCharge, "create", [[{"authorization": "AUTH_1", "amount": 50, "reference": "r1"}]], {}, "POST /bulkcharge",
     [{"authorization": "AUTH_1", "amount": 50, "reference": "r1"}]),
    (BulkCharge, "getall", [], {}, "GET /bulkcharge?perPage=10", None),
    (BulkCharge, "getone", ["BCH_1"], {}, "GET /bulkcharge/BCH_1", None),
    (BulkCharge, "charges", ["BCH_1"], {"status": "failed"}, "GET /bulkcharge/BCH_1/charges?perPage=10&status=failed",
     None),
    (BulkCharge, "pause", ["BCH_1"], {}, "GET /bulkcharge/pause/BCH_1", None),
    (BulkCharge, "resume", ["BCH_1"], {}, "GET /bulkcharge/resume/BCH_1", None),

    (Preauthorization, "initialize", ["a@b.c", 50], {"expire_after_days": 3, "metadata": {"a": 1}},
     "POST /preauthorization/initialize",
     {"email": "a@b.c", "amount": 50, "currency": "ZAR", "expire_after_days": 3, "metadata": '{"a": 1}'}),
    (Preauthorization, "reserve", ["a@b.c", 50, "AUTH_1"], {}, "POST /preauthorization/reserve_authorization",
     {"email": "a@b.c", "amount": 50, "currency": "ZAR", "authorization_code": "AUTH_1"}),
    (Preauthorization, "capture", ["r1", 50], {}, "POST /preauthorization/capture",
     {"reference": "r1", "amount": 50, "currency": "ZAR"}),
    (Preauthorization, "release", ["r1"], {}, "POST /preauthorization/release", {"reference": "r1"}),
    (Preauthorization, "verify", ["r1"], {}, "GET /preauthorization/verify/r1", None),
    (Preauthorization, "getall", [], {}, "GET /preauthorization?perPage=10", None),
    (CapitecPay, "requery", ["r1"], {}, "GET /capitec-pay/requery/r1", None),

    (Customer, "create", ["a@b.c"], {"metadata": {"a": 1}}, "POST /customer/",
     {"email": "a@b.c", "first_name": None, "last_name": None, "phone": None, "metadata": {"a": 1}}),
    (Customer, "update", ["CUS_1", "a@b.c"], {"phone": "07"}, "PUT /customer/CUS_1/",
     {"email": "a@b.c", "first_name": None, "last_name": None, "phone": "07"}),
    (Customer, "getall", [20], DATES, "GET /customer?perPage=20" + FROM_TO, None),
    (Customer, "getone", ["a@b.c"], {}, "GET /customer/a%40b.c", None),
    (Customer, "validate", ["CUS_1", "Jane", "Doe", "200", "058", "01"], {}, "POST /customer/CUS_1/identification",
     {"first_name": "Jane", "last_name": "Doe", "type": "bank_account", "country": "NG", "bvn": "200",
      "bank_code": "058", "account_number": "01"}),
    (Customer, "set_risk_action", ["CUS_1", "deny"], {}, "POST /customer/set_risk_action",
     {"customer": "CUS_1", "risk_action": "deny"}),
    (Customer, "initialize_authorization", ["a@b.c"], {"use_hosted_url": False},
     "POST /customer/authorization/initialize",
     {"email": "a@b.c", "channel": "direct_debit", "use_hosted_url": False}),
    (Customer, "verify_authorization", ["r1"], {}, "GET /customer/authorization/verify/r1", None),
    (Customer, "deactivate_authorization", ["AUTH_1"], {}, "POST /customer/authorization/deactivate",
     {"authorization_code": "AUTH_1"}),
    (Customer, "initialize_direct_debit", [7, {"number": "01"}, {"city": "Town"}], {},
     "POST /customer/7/initialize-direct-debit", {"account": {"number": "01"}, "address": {"city": "Town"}}),
    (Customer, "direct_debit_activation_charge", [7, 8], {}, "PUT /customer/7/directdebit-activation-charge",
     {"authorization_id": 8}),
    (Customer, "direct_debit_mandates", [7], {}, "GET /customer/7/directdebit-mandate-authorizations", None),

    (DirectDebit, "activation_charge", [[7, 8]], {}, "PUT /directdebit/activation-charge", {"customer_ids": [7, 8]}),
    (DirectDebit, "mandates", [], {"status": "active"},
     "GET /directdebit/mandate-authorizations?per_page=10&status=active", None),

    (DedicatedAccount, "create", ["CUS_1", "wema-bank"], {}, "POST /dedicated_account",
     {"customer": "CUS_1", "preferred_bank": "wema-bank"}),
    (DedicatedAccount, "assign", ["a@b.c", "Jane", "Doe", "07", "wema-bank"], {}, "POST /dedicated_account/assign",
     {"email": "a@b.c", "first_name": "Jane", "last_name": "Doe", "phone": "07", "preferred_bank": "wema-bank",
      "country": "NG"}),
    (DedicatedAccount, "getall", [], {"active": False}, "GET /dedicated_account?perPage=10&active=false", None),
    (DedicatedAccount, "getone", [7], {}, "GET /dedicated_account/7", None),
    (DedicatedAccount, "requery", ["01", "wema-bank"], {},
     "GET /dedicated_account/requery?account_number=01&provider_slug=wema-bank", None),
    (DedicatedAccount, "deactivate", [7], {}, "DELETE /dedicated_account/7", None),
    (DedicatedAccount, "add_split", ["CUS_1"], {"split_code": "SPL_1"}, "POST /dedicated_account/split",
     {"customer": "CUS_1", "split_code": "SPL_1"}),
    (DedicatedAccount, "remove_split", ["01"], {}, "DELETE /dedicated_account/split", {"account_number": "01"}),
    (DedicatedAccount, "providers", [], {}, "GET /dedicated_account/available_providers", None),

    (Plan, "create", ["Gold", 50, "quarterly"], {"invoice_limit": 4}, "POST /plan/",
     {"name": "Gold", "amount": 50, "interval": "quarterly", "invoice_limit": 4, "currency": None, "send_sms": False,
      "description": None, "hosted_page": False, "send_invoices": False, "hosted_page_url": None,
      "hosted_page_summary": None}),
    (Plan, "update", [7, "Gold", 50, "monthly"], {"update_existing_subscriptions": False}, "PUT /plan/7/",
     {"name": "Gold", "amount": 50, "interval": "monthly", "update_existing_subscriptions": False, "currency": None,
      "send_sms": False, "description": None, "hosted_page": False, "send_invoices": False, "hosted_page_url": None,
      "hosted_page_summary": None}),
    (Plan, "getall", [], {"interval": "monthly"}, "GET /plan?perPage=10&interval=monthly", None),
    (Plan, "getone", ["PLN_1"], {}, "GET /plan/PLN_1", None),

    (Subscription, "create", ["CUS_1", "PLN_1"], {}, "POST /subscription", {"customer": "CUS_1", "plan": "PLN_1"}),
    (Subscription, "getall", [], {}, "GET /subscription?perPage=10", None),
    (Subscription, "getone", ["SUB_1"], {}, "GET /subscription/SUB_1", None),
    (Subscription, "enable", ["SUB_1", "t"], {}, "POST /subscription/enable", {"code": "SUB_1", "token": "t"}),
    (Subscription, "disable", ["SUB_1", "t"], {}, "POST /subscription/disable", {"code": "SUB_1", "token": "t"}),
    (Subscription, "manage_link", ["SUB_1"], {}, "GET /subscription/SUB_1/manage/link", None),
    (Subscription, "send_manage_email", ["SUB_1"], {}, "POST /subscription/SUB_1/manage/email", None),

    (Subaccount, "create", ["Oasis", "058", "01", 30], {}, "POST /subaccount",
     {"business_name": "Oasis", "settlement_bank": "058", "account_number": "01", "percentage_charge": 30}),
    (Subaccount, "update", ["ACCT_1"], {"bank_code": "058", "active": False}, "PUT /subaccount/ACCT_1",
     {"settlement_bank": "058", "active": False}),
    (Subaccount, "getall", [], {}, "GET /subaccount?perPage=10", None),
    (Subaccount, "getone", ["ACCT_1"], {}, "GET /subaccount/ACCT_1", None),
    (Split, "create", ["Half", "percentage", "KES", [{"subaccount": "ACCT_1", "share": 50}]], {}, "POST /split",
     {"name": "Half", "type": "percentage", "currency": "KES", "subaccounts": [{"subaccount": "ACCT_1", "share": 50}]}),
    (Split, "update", [7], {"active": False}, "PUT /split/7", {"active": False}),
    (Split, "getall", [], {"active": True}, "GET /split?perPage=10&active=true", None),
    (Split, "getone", [7], {}, "GET /split/7", None),
    (Split, "add_subaccount", [7, "ACCT_1", 20], {}, "POST /split/7/subaccount/add",
     {"subaccount": "ACCT_1", "share": 20}),
    (Split, "remove_subaccount", [7, "ACCT_1"], {}, "POST /split/7/subaccount/remove", {"subaccount": "ACCT_1"}),

    (TransferRecipient, "create", ["mobile_money", "Jane", "07", "MPESA", "KES"], {}, "POST /transferrecipient",
     {"type": "mobile_money", "name": "Jane", "account_number": "07", "bank_code": "MPESA", "currency": "KES"}),
    (TransferRecipient, "create_bulk", [[{"name": "Jane"}]], {}, "POST /transferrecipient/bulk",
     {"batch": [{"name": "Jane"}]}),
    (TransferRecipient, "getall", [], {}, "GET /transferrecipient?perPage=10", None),
    (TransferRecipient, "getone", ["RCP_1"], {}, "GET /transferrecipient/RCP_1", None),
    (TransferRecipient, "update", ["RCP_1", "Jane"], {}, "PUT /transferrecipient/RCP_1", {"name": "Jane"}),
    (TransferRecipient, "delete", ["RCP_1"], {}, "DELETE /transferrecipient/RCP_1", None),
    (Transfer, "create", ["RCP_1", 50, "r1"], {"currency": "KES", "account_reference": "ACC"}, "POST /transfer",
     {"source": "balance", "recipient": "RCP_1", "amount": 50, "reference": "r1", "currency": "KES",
      "account_reference": "ACC"}),
    (Transfer, "create_bulk", [[{"recipient": "RCP_1"}]], {}, "POST /transfer/bulk",
     {"source": "balance", "transfers": [{"recipient": "RCP_1"}]}),
    (Transfer, "finalize", ["TRF_1", "123"], {}, "POST /transfer/finalize_transfer",
     {"transfer_code": "TRF_1", "otp": "123"}),
    (Transfer, "getall", [], {"use_cursor": True}, "GET /transfer?perPage=10&use_cursor=true", None),
    (Transfer, "getone", ["TRF_1"], {}, "GET /transfer/TRF_1", None),
    (Transfer, "verify", ["r1"], {}, "GET /transfer/verify/r1", None),
    (Transfer, "export", [], {"status": "failed"}, "GET /transfer/export?status=failed", None),
    (Transfer, "balance", [], {}, "GET /balance", None),
    (Transfer, "ledger", [], {}, "GET /balance/ledger?perPage=10", None),
    (Transfer, "resend_otp", ["TRF_1"], {}, "POST /transfer/resend_otp",
     {"transfer_code": "TRF_1", "reason": "transfer"}),
    (Transfer, "disable_otp", [], {}, "POST /transfer/disable_otp", None),
    (Transfer, "disable_otp_finalize", ["123"], {}, "POST /transfer/disable_otp_finalize", {"otp": "123"}),
    (Transfer, "enable_otp", [], {}, "POST /transfer/enable_otp", None),

    (Refund, "create", ["r1"], {}, "POST /refund", {"transaction": "r1"}),
    (Refund, "retry", [7, "NGN", "01", "9"], {}, "POST /refund/retry_with_customer_details/7",
     {"refund_account_details": {"currency": "NGN", "account_number": "01", "bank_id": "9"}}),
    (Refund, "getall", [], {"reference": "my-refund-001"}, "GET /refund?perPage=10&reference=my-refund-001", None),
    (Refund, "getone", [7], {}, "GET /refund/7", None),

    (Dispute, "getall", [], {"status": "pending"}, "GET /dispute?perPage=10&status=pending", None),
    (Dispute, "getone", [7], {}, "GET /dispute/7", None),
    (Dispute, "for_transaction", [7], {}, "GET /dispute/transaction/7", None),
    (Dispute, "update", [7, 50], {}, "PUT /dispute/7", {"refund_amount": 50}),
    (Dispute, "add_evidence", [7, "a@b.c", "Jane", "07", "Shoes"], {}, "POST /dispute/7/evidence",
     {"customer_email": "a@b.c", "customer_name": "Jane", "customer_phone": "07", "service_details": "Shoes"}),
    (Dispute, "upload_url", [7, "a b.pdf"], {}, "GET /dispute/7/upload_url?upload_filename=a+b.pdf", None),
    (Dispute, "resolve", [7, "declined", "Sent", 0, "f.pdf"], {}, "PUT /dispute/7/resolve",
     {"resolution": "declined", "message": "Sent", "refund_amount": 0, "uploaded_filename": "f.pdf"}),
    (Dispute, "export", [], {}, "GET /dispute/export", None),
    (Settlement, "getall", [], {"subaccount": "none"}, "GET /settlement?perPage=10&subaccount=none", None),
    (Settlement, "transactions", [7], {"page": 2}, "GET /settlement/7/transactions?perPage=10&page=2", None),

    (PaymentRequest, "create", ["CUS_1"], {"line_items": [{"name": "a", "amount": 5}]}, "POST /paymentrequest",
     {"customer": "CUS_1", "line_items": [{"name": "a", "amount": 5}]}),
    (PaymentRequest, "update", ["PRQ_1"], {"draft": False}, "PUT /paymentrequest/PRQ_1", {"draft": False}),
    (PaymentRequest, "getall", [], {}, "GET /paymentrequest?perPage=10", None),
    (PaymentRequest, "getone", ["PRQ_1"], {}, "GET /paymentrequest/PRQ_1", None),
    (PaymentRequest, "verify", ["PRQ_1"], {}, "GET /paymentrequest/verify/PRQ_1", None),
    (PaymentRequest, "notify", ["PRQ_1"], {}, "POST /paymentrequest/notify/PRQ_1", None),
    (PaymentRequest, "totals", [], {}, "GET /paymentrequest/totals", None),
    (PaymentRequest, "finalize", ["PRQ_1", False], {}, "POST /paymentrequest/finalize/PRQ_1",
     {"send_notification": False}),
    (PaymentRequest, "archive", ["PRQ_1"], {}, "POST /paymentrequest/archive/PRQ_1", None),

    (Page, "create", ["Shoes"], {"slug": "shoes"}, "POST /page", {"name": "Shoes", "slug": "shoes"}),
    (Page, "update", ["shoes"], {"active": False}, "PUT /page/shoes", {"active": False}),
    (Page, "getall", [], {}, "GET /page?perPage=10", None),
    (Page, "getone", ["shoes"], {}, "GET /page/shoes", None),
    (Page, "check_slug", ["shoes"], {}, "GET /page/check_slug_availability/shoes", None),
    (Page, "add_products", [7, [1, 2]], {}, "POST /page/7/product", {"product": [1, 2]}),
    (Product, "create", ["Shoe", "Left", 50, "KES"], {"quantity": 0}, "POST /product",
     {"name": "Shoe", "description": "Left", "price": 50, "currency": "KES", "quantity": 0}),
    (Product, "update", [7], {"price": 60}, "PUT /product/7", {"price": 60}),
    (Product, "getall", [], {}, "GET /product?perPage=10", None),
    (Product, "getone", [7], {}, "GET /product/7", None),
    (Product, "delete", [7], {}, "DELETE /product/7", None),
    (Storefront, "create", ["Shop"], {"slug": "shop"}, "POST /storefront", {"name": "Shop", "slug": "shop"}),
    (Storefront, "update", [7], {"name": "Shop"}, "PUT /storefront/7", {"name": "Shop"}),
    (Storefront, "getall", [], {}, "GET /storefront?perPage=10", None),
    (Storefront, "getone", [7], {}, "GET /storefront/7", None),
    (Storefront, "delete", [7], {}, "DELETE /storefront/7", None),
    (Storefront, "check_slug", ["shop"], {}, "GET /storefront/verify/shop", None),
    (Storefront, "orders", [7], {}, "GET /storefront/7/order", None),
    (Storefront, "add_products", [7, [1]], {}, "POST /storefront/7/product", {"products": [1]}),
    (Storefront, "products", [7], {}, "GET /storefront/7/product", None),
    (Storefront, "publish", [7], {}, "POST /storefront/7/publish", None),
    (Storefront, "duplicate", [7], {}, "POST /storefront/7/duplicate", None),
    (Order, "create", ["CUS_1", [{"product": 1, "quantity": 2}]], {}, "POST /order",
     {"customer": "CUS_1", "line_items": [{"product": 1, "quantity": 2}]}),
    (Order, "getall", [], {}, "GET /order?perPage=10", None),
    (Order, "getone", [7], {}, "GET /order/7", None),
    (Order, "for_product", [7], {}, "GET /order/product/7", None),
    (Order, "validate", ["ORD_1"], {}, "GET /order/ORD_1/validate", None),

    (Terminal, "send_event", ["T1", "invoice", "process", {"id": 7}], {}, "POST /terminal/T1/event",
     {"type": "invoice", "action": "process", "data": {"id": 7}}),
    (Terminal, "event_status", ["T1", "E1"], {}, "GET /terminal/T1/event/E1", None),
    (Terminal, "status", ["T1"], {}, "GET /terminal/T1/presence", None),
    (Terminal, "getall", [], {}, "GET /terminal?perPage=10", None),
    (Terminal, "getone", ["T1"], {}, "GET /terminal/T1", None),
    (Terminal, "update", ["T1", "Till"], {}, "PUT /terminal/T1", {"name": "Till"}),
    (Terminal, "commission", ["S1"], {}, "POST /terminal/commission_device", {"serial_number": "S1"}),
    (Terminal, "decommission", ["S1"], {}, "POST /terminal/decommission_device", {"serial_number": "S1"}),
    (VirtualTerminal, "create", ["Till", [{"target": "+27", "name": "Jane"}]], {}, "POST /virtual_terminal",
     {"name": "Till", "destinations": [{"target": "+27", "name": "Jane"}]}),
    (VirtualTerminal, "update", ["VT_1", "Till"], {}, "PUT /virtual_terminal/VT_1", {"name": "Till"}),
    (VirtualTerminal, "getall", [], {"search": "Till"}, "GET /virtual_terminal?perPage=10&search=Till", None),
    (VirtualTerminal, "getone", ["VT_1"], {}, "GET /virtual_terminal/VT_1", None),
    (VirtualTerminal, "deactivate", ["VT_1"], {}, "PUT /virtual_terminal/VT_1/deactivate", None),
    (VirtualTerminal, "assign_destinations", ["VT_1", [{"target": "+27"}]], {},
     "POST /virtual_terminal/VT_1/destination/assign", {"destinations": [{"target": "+27"}]}),
    (VirtualTerminal, "unassign_destinations", ["VT_1", ["+27"]], {},
     "POST /virtual_terminal/VT_1/destination/unassign", {"targets": ["+27"]}),
    (VirtualTerminal, "add_split", ["VT_1", "SPL_1"], {}, "PUT /virtual_terminal/VT_1/split_code",
     {"split_code": "SPL_1"}),
    (VirtualTerminal, "remove_split", ["VT_1", "SPL_1"], {}, "DELETE /virtual_terminal/VT_1/split_code",
     {"split_code": "SPL_1"}),

    (Integration, "payment_session_timeout", [], {}, "GET /integration/payment_session_timeout", None),
    (Integration, "update_payment_session_timeout", [0], {}, "PUT /integration/payment_session_timeout",
     {"timeout": 0}),
    (ApplePay, "register_domain", ["b.c"], {}, "POST /apple-pay/domain", {"domainName": "b.c"}),
    (ApplePay, "domains", [], {}, "GET /apple-pay/domain", None),
    (ApplePay, "unregister_domain", ["b.c"], {}, "DELETE /apple-pay/domain", {"domainName": "b.c"}),
    (WebhookEndpoint, "available_events", [], {}, "GET " + HOOKS + "/events-catalog", None),
    (WebhookEndpoint, "create", ["Main", "https://b.c", ["*"]], {}, "POST " + HOOKS + "/endpoints",
     {"name": "Main", "url": "https://b.c", "events": ["*"]}),
    (WebhookEndpoint, "update", ["WHK_1"], {"enabled": False}, "PATCH " + HOOKS + "/endpoints/WHK_1",
     {"enabled": False}),
    (WebhookEndpoint, "getall", [], {"next": "abc="}, "GET " + HOOKS + "/endpoints?limit=10&next=abc%3D", None),
    (WebhookEndpoint, "getone", ["WHK_1"], {}, "GET " + HOOKS + "/endpoints/WHK_1", None),
    (WebhookEndpoint, "delete", ["WHK_1"], {}, "DELETE " + HOOKS + "/endpoints/WHK_1", None),
    (WebhookEndpoint, "ping", ["WHK_1"], {}, "POST " + HOOKS + "/endpoints/WHK_1/ping", None),
    (WebhookEvent, "getall", [], {"status": "Failed"}, "GET " + HOOKS + "/events?status=Failed&limit=10", None),
    (WebhookEvent, "getone", ["e1"], {}, "GET " + HOOKS + "/events/e1", None),
    (WebhookEvent, "lookup", [7], {}, "GET " + HOOKS + "/events/lookup?reference=7", None),
    (WebhookEvent, "resend", [["e1"]], {}, "POST " + HOOKS + "/events/resend", {"ids": ["e1"]}),
    (WebhookEvent, "resend_matching", [], {"status": "Failed", **DATES},
     "POST " + HOOKS + "/events/resend-matching?preview=true",
     {"filters": {"status": "Failed", "from": "2026-01-01", "to": "2026-01-31"}}),
    (WebhookEvent, "resend_matching", [False], {"status": "Failed"}, "POST " + HOOKS + "/events/resend-matching",
     {"filters": {"status": "Failed"}}),

    (Bank, "getall", ["south africa"], {}, "GET /bank?country=south+africa", None),
    (Bank, "resolve_account", ["01", "058"], {}, "GET /bank/resolve?account_number=01&bank_code=058", None),
    (Bank, "validate_account", ["Jane", "01", "personal", "632005", "ZA", "identityNumber"], {},
     "POST /bank/validate",
     {"account_name": "Jane", "account_number": "01", "account_type": "personal", "bank_code": "632005",
      "country_code": "ZA", "document_type": "identityNumber"}),
    (Bank, "resolve_card", ["539983"], {}, "GET /decision/bin/539983", None),
    (Bank, "countries", [], {}, "GET /country", None),
    (Bank, "states", ["CA"], {}, "GET /address_verification/states?country=CA", None),
]


def reply(status_code, body, headers=None):
    response = requests.Response()
    response.status_code = status_code
    response._content = json.dumps(body).encode()
    response.headers.update(headers or {})
    return response


class EndpointTestCase(unittest.TestCase):
    def setUp(self):
        self.answer = reply(200, {"status": True, "message": "ok", "data": []})
        self.sent = []
        for method in ("get", "post", "put", "patch", "delete"):
            patcher = patch("paystack4python.baseapi.requests." + method, self.responder(method.upper()))
            patcher.start()
            self.addCleanup(patcher.stop)

    def responder(self, method):
        def respond(url, data=None, **kwargs):
            self.sent.append((method + " " + url, json.loads(data) if data else None))
            return self.answer
        return respond


class RequestTests(EndpointTestCase):
    def test_each_method_sends_the_right_request(self):
        for cls, name, args, kwargs, request, body in CALLS:
            with self.subTest(cls=cls.__name__, method=name):
                self.sent.clear()
                result = getattr(cls("sk_test_xxx"), name)(*args, **kwargs)
                self.assertEqual(result, (200, True, "ok", []))
                method, path = request.split(" ", 1)
                self.assertEqual(self.sent, [(method + " " + BASE + path, body)])

    def test_no_method_is_missing_from_the_list(self):
        listed = {(cls, name) for cls, name, *_ in CALLS}
        for _, cls in inspect.getmembers(paystack4python, inspect.isclass):
            if issubclass(cls, BaseAPI):
                for name, _ in inspect.getmembers(cls, inspect.isfunction):
                    if not name.startswith("_"):
                        self.assertIn((cls, name), listed)

    def test_an_id_cannot_be_empty_or_change_the_address(self):
        for bad in (None, "", ".", ".."):
            with self.assertRaises(InvalidDataError):
                Product("sk_test_xxx").delete(bad)
        self.assertEqual(self.sent, [])
        Product("sk_test_xxx").delete("../customer?x=1")
        self.assertEqual(self.sent[0][0], "DELETE " + BASE + "/product/..%2Fcustomer%3Fx%3D1")

    def test_a_negative_amount_is_never_sent(self):
        for call in (
            lambda: Refund("sk_test_xxx").create("r1", -1),
            lambda: Transfer("sk_test_xxx").create("RCP_1", -1, "r1"),
            lambda: Charge("sk_test_xxx").create("a@b.c", -1),
        ):
            with self.assertRaises(InvalidDataError):
                call()
        self.assertEqual(self.sent, [])

    def test_new_plan_intervals(self):
        self.assertEqual(validate_interval("quarterly"), "quarterly")
        self.assertEqual(validate_interval("biannually"), "biannually")


class ReplyTests(EndpointTestCase):
    def test_a_reply_is_a_tuple_with_page_details(self):
        self.answer = reply(200, {"status": True, "message": "ok", "data": [1], "meta": {"next": "abc"}})
        result = Transfer("sk_test_xxx").getall()
        status_code, ok, message, data = result
        self.assertEqual((status_code, ok, message, data), (200, True, "ok", [1]))
        self.assertEqual((result.ok, result.data, result.meta), (True, [1], {"next": "abc"}))
        self.assertIsNone(result.error_code)
        for copied in (copy.deepcopy(result), pickle.loads(pickle.dumps(result))):
            self.assertEqual((copied, copied.meta), (result, {"next": "abc"}))

    def test_an_error_has_its_code_and_hint(self):
        for status_code in (400, 404):
            self.answer = reply(status_code, {
                "status": False, "message": "no", "type": "validation_error", "code": "missing_params",
                "meta": {"nextStep": "Provide all required params"},
            })
            result = Refund("sk_test_xxx").create("r1")
            self.assertFalse(result.ok)
            self.assertEqual((result.error_type, result.error_code), ("validation_error", "missing_params"))
            self.assertEqual(result.meta["nextStep"], "Provide all required params")

    def test_too_many_requests_says_when_to_try_again(self):
        self.answer = reply(429, {"status": False, "message": "slow down", "code": "rate_limited"},
                            {"x-ratelimit-reset": "42"})
        self.assertEqual(Bank("sk_test_xxx").countries().retry_after, 42)

    def test_an_accepted_request_keeps_its_data(self):
        self.answer = reply(202, {"status": True, "message": "Resend accepted", "data": {"count": 2}})
        self.assertEqual(WebhookEvent("sk_test_xxx").resend(["e1", "e2"]), (202, True, "Resend accepted", {"count": 2}))


if __name__ == '__main__':
    unittest.main()
