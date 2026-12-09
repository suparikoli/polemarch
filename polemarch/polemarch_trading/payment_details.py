"""Payment Details on Security Sale: how the money moved, step by step.

Descriptive only. `payments` stays the record of what was applied to the sale
and drives `payment_type`; these rows have no ledger, wallet or header effect.
A row linked to a Wallet Transaction takes its amount, date and reference from
it, so the wallet stays the only owner of those values. Totals are never stored.
"""

import re

import frappe
from frappe import _
from frappe.utils import flt, getdate

DOCTYPE = "Security Payment Detail"
BANK, NOTE = "Bank receipt", "Note"
STEP_FOR = {
    "Deposit": "Paid in", "Fee": "Fee", "Fee Refund": "Fee refund",
    "Buy Settlement": "Order debit", "Reversal": "Reversal",
}
# The wallet calls many different movements "Adjustment", so the step (never the
# amount) may be named by hand on those rows, in the direction it really moved.
ADJUSTMENT_STEPS = {"Credit": ("Adjustment", "Reversal"), "Debit": ("Adjustment", "Order debit")}
# Our own document numbers must not reach a customer.
INTERNAL = re.compile(r"\b(ACC-[A-Z]+-\d|POL-(?!SS-)[A-Z]+-\d|IBL-[A-Z]*\d)", re.I)


def _wallet_fields():
    fields = ["name", "customer", "amount", "direction", "txn_type", "posting_datetime", "is_cancelled"]
    if frappe.get_meta("Wallet Transaction").has_field("external_reference"):
        fields.append("external_reference")
    return fields


def row_from_wallet(txn) -> dict:
    credit = txn.direction == "Credit"
    amount = flt(txn.amount, 2)
    return {
        "row_date": getdate(txn.posting_datetime),
        "step": STEP_FOR.get(txn.txn_type, "Adjustment"),
        # Only a deposit's external reference is a bank UTR; on other rows it can
        # be a cart id, and Cashfree's own id means nothing to the customer.
        "reference": (txn.get("external_reference") if txn.txn_type == "Deposit" else None) or None,
        "amount_in": amount if credit else 0,
        "amount_out": 0 if credit else amount,
        "wallet_transaction": txn.name,
    }


def validate(doc):
    rows = doc.get("payment_details") or []
    if not rows:
        return
    wallets = [r.wallet_transaction for r in rows if r.wallet_transaction]
    journals = [r.journal_entry for r in rows if r.journal_entry]
    txns = {t.name: t for t in frappe.get_all("Wallet Transaction", {"name": ["in", wallets]}, _wallet_fields())} if wallets else {}
    posted = set(frappe.get_all("Journal Entry", {"name": ["in", journals], "docstatus": 1}, pluck="name")) if journals else set()
    customer = doc.party if doc.party_type == "Customer" else None
    seen = set()
    for r in rows:
        at = _("Payment Details row {0}:").format(r.idx) + " "
        if r.wallet_transaction:
            if r.wallet_transaction in seen:
                frappe.throw(at + _("Wallet Transaction {0} is already listed.").format(r.wallet_transaction))
            seen.add(r.wallet_transaction)
            txn = txns.get(r.wallet_transaction)
            if not txn or txn.customer != customer:
                frappe.throw(at + _("Wallet Transaction {0} does not belong to this customer.").format(r.wallet_transaction))
            named = r.step
            r.update({k: v for k, v in row_from_wallet(txn).items() if not (k == "reference" and not v)})
            if txn.txn_type == "Adjustment" and named in ADJUSTMENT_STEPS[txn.direction]:
                r.step = named
        if flt(r.amount_in) < 0 or flt(r.amount_out) < 0:
            frappe.throw(at + _("an amount cannot be negative."))
        has_in, has_out = bool(flt(r.amount_in)), bool(flt(r.amount_out))
        if r.step == NOTE:
            if has_in or has_out:
                frappe.throw(at + _("a Note has no amount."))
            if not (r.note or "").strip():
                frappe.throw(at + _("a Note needs text."))
        elif has_in == has_out:
            frappe.throw(at + _("enter either In or Out."))
        if r.journal_entry and r.journal_entry not in posted:
            frappe.throw(at + _("Journal Entry {0} is not submitted.").format(r.journal_entry))
        if r.step == BANK:
            r.print_row = 0  # it repeats money already shown as Paid in
        if r.print_row and INTERNAL.search(f"{r.reference or ''} {r.note or '' if r.step == NOTE else ''}"):
            frappe.throw(at + _("a printed row cannot show our own document numbers."))
    _warn_shared(doc, wallets)


def _warn_shared(doc, wallets):
    if not wallets:
        return
    others = frappe.get_all(
        DOCTYPE, {"wallet_transaction": ["in", wallets], "parenttype": "Security Sale", "parent": ["!=", doc.name or ""]},
        ["parent", "wallet_transaction"], limit=20)
    if others:
        frappe.msgprint(
            _("Also listed on another sale: {0}").format(", ".join(f"{o.wallet_transaction} ({o.parent})" for o in others)),
            indicator="orange", alert=True)


def release_links_on_cancel(doc, method=None):
    """The rows only describe a payment, so they never stop the linked entry
    from being cancelled. Frappe refuses to save a row that links a cancelled
    document, so the link is dropped and its number kept in the note, which
    prints only on a Note row."""
    doc.ignore_linked_doctypes = (*(doc.get("ignore_linked_doctypes") or ()), DOCTYPE)
    field = "wallet_transaction" if doc.doctype == "Wallet Transaction" else "journal_entry"
    text = _("{0} {1} was cancelled.").format(_(doc.doctype), doc.name)
    for row in frappe.get_all(DOCTYPE, {field: doc.name}, ["name", "note"]):
        note = "\n".join(filter(None, [row.note, text]))
        frappe.db.set_value(DOCTYPE, row.name, {field: None, "note": note}, update_modified=False)


@frappe.whitelist()
def wallet_rows(sale: str, start: int = 0):
    """Wallet entries of this sale's customer, oldest first, not yet listed on it."""
    doc = frappe.get_doc("Security Sale", sale)
    doc.check_permission("write")
    if doc.party_type != "Customer" or not frappe.has_permission("Wallet Transaction", "read"):
        return []
    listed = [r.wallet_transaction for r in doc.payment_details if r.wallet_transaction]
    filters = {"customer": doc.party, "company": doc.company, "docstatus": 1, "is_cancelled": 0}
    if listed:
        filters["name"] = ["not in", listed]
    txns = frappe.get_list("Wallet Transaction", filters, _wallet_fields(),
                           order_by="posting_datetime, name", limit_start=int(start), limit=100)
    return [row_from_wallet(t) for t in txns]
