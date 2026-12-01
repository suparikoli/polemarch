"""Payment Details on Security Sale. Test sites only; every test rolls back."""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import flt

from polemarch.polemarch_trading import payment_details as pd
from polemarch.polemarch_trading.tests import test_classification_and_fifo as base

PRINT = "Mithtech Sales Order (Shares)"


class TestPaymentDetails(IntegrationTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if frappe.local.site == "e16.mith.tech":
            raise RuntimeError("never run on e16")
        base.CO = frappe.defaults.get_global_default("company")
        base.ABBR = frappe.db.get_value("Company", base.CO, "abbr")
        if not frappe.db.exists("Security Type", "Unlisted Shares"):
            frappe.get_doc({"doctype": "Security Type", "type_name": "Unlisted Shares"}).insert()
        base._setup()
        for name, root, parent in (("Securities Inventory - Trading", "Asset", "Current Assets"),
                                   ("Long-Term Investments", "Asset", "Current Assets"),
                                   ("Trading COGS - Securities", "Expense", "Indirect Expenses"),
                                   ("Trading Revenue - Securities", "Income", "Direct Income")):
            base._ensure_account(name, root, parent)
        base.CLEARING = base._acc("Securities Trade Clearing")
        base._buy(1000, 100, "Stock in Trade", "2026-04-02")
        pass

    def setUp(self):
        self.sale = base._sell(10, 120, "Stock in Trade", "2026-10-17")


    def rows(self, *rows):
        self.sale = frappe.get_doc("Security Sale", self.sale.name)
        self.sale.set("payment_details", [])
        for r in rows:
            self.sale.append("payment_details", {"print_row": 1, **r})
        self.sale.save()
        return self.sale

    def bad(self, *rows):
        self.assertRaises(frappe.ValidationError, self.rows, *rows)

    def test_rows_editable_after_submit_without_ledger_effect(self):
        before = (frappe.db.count("GL Entry"), frappe.db.count("Journal Entry"), frappe.db.count("Wallet Transaction"))
        old = [(p.payment_type, flt(p.amount)) for p in self.sale.payments]
        kind = self.sale.payment_type
        s = self.rows(*[{"row_date": "2026-10-16", "step": "Paid in", "reference": str(i), "amount_in": 10} for i in range(50)])
        s.reload()
        self.assertEqual(len(s.payment_details), 50)
        self.assertEqual(before, (frappe.db.count("GL Entry"), frappe.db.count("Journal Entry"), frappe.db.count("Wallet Transaction")))
        self.assertEqual([(p.payment_type, flt(p.amount)) for p in s.payments], old)
        self.assertEqual(s.payment_type, kind)

    def test_amount_rules(self):
        self.bad({"step": "Paid in", "amount_in": 1, "amount_out": 1})
        self.bad({"step": "Paid in"})
        self.bad({"step": "Fee", "amount_out": -1})
        self.bad({"step": "Note", "note": "x", "amount_in": 1})
        self.bad({"step": "Note"})

    def test_internal_numbers_cannot_print(self):
        for ref in ("ACC-JV-2026-1", "POL-WT-2026-00025", "IBL-FY2627D-00646"):
            self.bad({"step": "Paid in", "amount_in": 1, "reference": ref})
        self.rows({"step": "Paid in", "amount_in": 1, "reference": "ACC-JV-2026-1", "print_row": 0})
        self.rows({"step": "Note", "note": "Paid with POL-SS-2026-00063"})

    def test_bank_receipt_never_prints(self):
        self.assertFalse(self.rows({"step": "Bank receipt", "amount_in": 5}).payment_details[0].print_row)

    def wallet(self, customer, name="POL-WT-T-1", direction="Credit", kind="Deposit", amount=6000):
        return frappe._dict(name=name, customer=customer, amount=amount, direction=direction, txn_type=kind,
                            posting_datetime="2026-10-15 15:00:00", is_cancelled=0, external_reference="628814453851" if kind == "Deposit" else "cart_01M5", cashfree_reference="6749549967")

    def check(self, txn, *rows):
        self.sale.set("payment_details", [])
        for r in rows:
            self.sale.append("payment_details", r)
        get_all = frappe.get_all
        with patch.object(pd.frappe, "get_all", side_effect=lambda dt, *a, **k: [txn] if dt == "Wallet Transaction" else get_all(dt, *a, **k)):
            pd.validate(self.sale)

    def test_wallet_row_takes_its_values_from_the_wallet(self):
        t = self.wallet(self.sale.party)
        self.check(t, {"step": "Fee", "wallet_transaction": t.name, "amount_out": 99, "reference": "typed"})
        r = self.sale.payment_details[0]
        self.assertEqual((r.step, r.amount_in, r.amount_out, r.reference, str(r.row_date)), ("Paid in", 6000, 0, "628814453851", "2026-10-15"))

    def test_adjustment_step_can_be_named_but_not_its_amount(self):
        for direction, kind, step, want in (
            ("Debit", "Adjustment", "Order debit", "Order debit"), ("Debit", "Adjustment", "Paid in", "Adjustment"),
            ("Credit", "Adjustment", "Reversal", "Reversal"), ("Credit", "Adjustment", "Order debit", "Adjustment"),
            ("Debit", "Fee", "Order debit", "Fee"), ("Credit", "Deposit", "Reversal", "Paid in"),
        ):
            t = self.wallet(self.sale.party, direction=direction, kind=kind, amount=14964.95)
            self.check(t, {"step": step, "wallet_transaction": t.name, "amount_in": 1, "amount_out": 1})
            r = self.sale.payment_details[0]
            self.assertEqual((r.step, r.amount_in, r.amount_out), (want, *((14964.95, 0) if direction == "Credit" else (0, 14964.95))))

    def test_order_number_kept_when_the_wallet_has_no_reference(self):
        t = self.wallet(self.sale.party, direction="Debit", kind="Adjustment")
        self.check(t, {"step": "Order debit", "wallet_transaction": t.name, "reference": "#40"})
        self.assertEqual(self.sale.payment_details[0].reference, "#40")

    def test_wallet_row_of_another_customer_or_repeated(self):
        t = self.wallet("Someone else")
        self.assertRaises(frappe.ValidationError, self.check, t, {"step": "Paid in", "wallet_transaction": t.name})
        t = self.wallet(self.sale.party)
        row = {"step": "Paid in", "wallet_transaction": t.name}
        self.assertRaises(frappe.ValidationError, self.check, t, row, dict(row))

    def test_unsubmitted_journal_entry(self):
        self.bad({"step": "Bank receipt", "amount_in": 1, "journal_entry": "ACC-JV-NOPE"})

    def test_linked_journal_can_still_be_cancelled(self):
        je = frappe.get_doc({"doctype": "Journal Entry", "company": base.CO, "posting_date": "2026-10-20", "accounts": [
            {"account": base.CLEARING, "debit_in_account_currency": 5},
            {"account": base._acc("Securities Gifted - Business Promotion"), "credit_in_account_currency": 5,
             "cost_center": frappe.db.get_value("Company", base.CO, "cost_center")}]})
        je.insert()
        je.submit()
        self.rows({"step": "Bank receipt", "amount_in": 5, "journal_entry": je.name})
        je.reload()
        je.cancel()
        self.assertEqual(je.docstatus, 2)
        self.sale.reload()
        self.assertFalse(self.sale.payment_details[0].journal_entry)
        self.assertIn(je.name, self.sale.payment_details[0].note)
        self.sale.save()  # a row kept from before its journal was cancelled does not block the sale

    def test_wallet_rows_needs_write_permission(self):
        user = frappe.get_doc({"doctype": "User", "email": "pd-view@example.com", "first_name": "PD", "send_welcome_email": 0,
                               "roles": [{"role": "Accounts User"}]}).insert(ignore_if_duplicate=True)
        with self.set_user(user.name):
            self.assertRaises(frappe.PermissionError, pd.wallet_rows, self.sale.name)
            self.assertRaises(frappe.PermissionError, self.rows, {"step": "Paid in", "amount_in": 1})

    def html(self):
        import os
        path = os.environ["PD_TEMPLATE"]
        return frappe.render_template(open(path).read(), {"doc": frappe.get_doc("Security Sale", self.sale.name)})

    def test_print(self):
        import os
        if not os.environ.get("PD_TEMPLATE"):
            self.skipTest("PD_TEMPLATE not set")
        self.rows({"step": "Paid in", "reference": "628814453851", "amount_in": 62000}, {"step": "Fee", "amount_out": 70.8},
                  {"step": "Order debit", "reference": "#39", "amount_out": 60010.62}, {"step": "Bank receipt", "amount_in": 777.77},
                  {"step": "Note", "note": "<b>hello</b>"})
        self.assertNotIn("Payment details", self.html())
        self.sale.print_payment_details = 1
        self.sale.save()
        h = self.html()
        for want in ("Payment details", "628814453851", "62,000.00", "60,081.42", "1,918.58", "&lt;b&gt;hello"):
            self.assertIn(want, h)
        self.assertNotIn("777.77", h)
        self.rows()
        self.assertNotIn("Payment details", self.html())
        self.sale.reload()
        self.sale.print_payment_details = 0
        self.sale.save()

    def test_sale_cancel_keeps_rows(self):
        self.rows({"step": "Paid in", "amount_in": 1})
        self.sale.reload()
        self.sale.cancel()
        self.assertEqual(len(frappe.get_doc("Security Sale", self.sale.name).payment_details), 1)

    def real_wallet_txn(self):
        from framith_wallet import wallet as w
        settings = w.wallet_settings(base.CO)
        if not settings.get("enable_customer_wallet") or not settings.get("wallet_liability_account"):
            self.skipTest("customer wallets are off on this site")
        wallet = w.ensure_wallet(self.sale.party, base.CO)
        return w.apply_delta(wallet, "Deposit", "Credit", 7, idempotency_key=frappe.generate_hash(length=12))

    def test_shared_wallet_entry_warns_but_saves(self):
        name = self.real_wallet_txn()
        self.rows({"step": "Paid in", "wallet_transaction": name})
        other = base._sell(1, 120, "Stock in Trade", "2026-10-18")
        other = frappe.get_doc("Security Sale", other.name)
        other.append("payment_details", {"step": "Paid in", "wallet_transaction": name})
        frappe.clear_messages()
        other.save()
        self.assertIn(self.sale.name, str(frappe.get_message_log()))

    def test_linked_wallet_entry_is_released_on_cancel(self):
        name = self.real_wallet_txn()
        self.rows({"step": "Paid in", "wallet_transaction": name})
        doc = frappe.get_doc("Wallet Transaction", name)
        pd.release_links_on_cancel(doc)
        self.assertIn(pd.DOCTYPE, doc.ignore_linked_doctypes)
        self.sale.reload()
        self.assertFalse(self.sale.payment_details[0].wallet_transaction)
        self.assertIn(name, self.sale.payment_details[0].note)

    def test_roles(self):
        self.rows({"step": "Paid in", "amount_in": 1})
        for role, can in (("Accounts Manager", 1), ("Polemarch Trader", 1), ("Polemarch Settlement Officer", 0),
                          ("Polemarch Compliance Officer", 0), ("Accounts User", 0)):
            email = f"pd-{frappe.scrub(role)}@example.com"
            if not frappe.db.exists("User", email):
                frappe.get_doc({"doctype": "User", "email": email, "first_name": role, "send_welcome_email": 0,
                                "roles": [{"role": role}]}).insert()
            doc = frappe.get_doc("Security Sale", self.sale.name)
            self.assertEqual(bool(doc.has_permission("write", user=email)), bool(can), role)
            self.assertTrue(doc.has_permission("read", user=email), role)
