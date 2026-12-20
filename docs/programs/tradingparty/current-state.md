# Current state: how Polemarch parties, trading and wallets work (2026-12-12)

Read-only study of the code (polemarch 178a819, framith_wallet 2a70847, framith_cr8, framith_flowengine) and of e16.mith.tech data. Basis for the redone G1 packs.

## 1. Facts from e16 (read-only queries, 2026-12-12)
- Customers: 54 (Polemarch 36, Dealer 11, Commercial 6, Corporate Action 1); 3 Mithtech-only.
- Security Purchase: 48 submitted, all party Customer, all paid through "Securities Trade Clearing" (type Temporary), all Stock in Trade.
- Security Sale: 64 submitted, all party Customer; 48 through the clearing account, 16 on credit to "1310 Debtors" (Receivable).
- GL party tags: only on Debtors, 28 entries, 11 Customers. Open receivables: 4 parties, Rs 6,75,498; only one is Polemarch (Dilip Kishorbhai Solanki, Rs 1,58,499), the other three are Commercial (Rs 5,16,999).
- Sales Invoices: 5, all Mithtech "Commercial". Polemarch has never raised one.
- Wallets: 11, all on one company account "Customer Wallet Liability" (no account type). 0 GL entries carry a party there. 1 account balance of Rs 17,220.
- Wallet audit on e16 fails every night: 9 wallets "balance vs ledger" and the aggregate check.
- Balances: Securities Inventory - Trading 2,12,271.20; Long-Term Investments 39,100; Trade Clearing 0.
- ERPNext Party Types: Customer (Receivable); Supplier, Employee, Shareholder (Payable).
- Installed on e16: framith_cr8, framith_flowengine, framith_wallet, lending. Not installed: framith_kyc.

## 2. Trading and accounting (polemarch)
- Security (ISIN) has no party. No setting drives trading accounts; they are found by name and Company defaults.
- Security Purchase: creates an Investment Holding (class chosen), lowers the party's Customer Holding, optional wallet Sell Payout, one JE: DR Securities Inventory - Trading, CR Bank/Cash/Creditors/wallet liability.
- Security Sale: FIFO over holdings (Stock in Trade first, then Investment), submits an Investment Disposal, raises Customer Holding, COGS JE (DR Trading COGS, CR inventory account per lot class), optional wallet Buy Settlement, revenue JE (DR Bank/Cash/Debtors/wallet liability, CR Trading Revenue).
- A JE line carries the party only when its account is Receivable or Payable. So only credit sales name a party in the ledger.
- Portfolio Transfer: approval workflow, reclassifies a holding, posts a JE; undone only by a reverse transfer.
- Passbook and its report already group by (party_type, party). Holdings reports read Investment Holding.
- Number cards and charts count Polemarch Sales Invoices, so they show zero on e16.
- Every auto JE carries custom_source_doctype and custom_source_name.

## 3. Parties, KYC, storefront (polemarch)
- A Polemarch party today is a Customer, which is also the wallet key, the storefront identity and the Customer Holding key.
- About 30 custom fields on Customer, all permlevel 0: KYC status, DOB, Aadhaar last 4, hash and full number, PAN and Aadhaar images, address as per PAN, net worth, income, client ID, VBA ID, demat, CMR, DP Details and Bank Details tables.
- KYC status is set by hand (api/kyc.py). The role "Polemarch KYC Approver" is checked in code but never created.
- overrides/customer.py: placeholder primary Contact on insert, name sync from Contact, wallet filter. crm.py carries the Mithtech-only tick from Lead.
- Storefront: ensure_customer by medusa_customer_id, then email. Storefront Order.customer. Funded orders reserve the wallet and draft Security Sales.
- No web portal. User-to-party mapping is Customer.email_id = session user.
- medusync patch v1_7 deletes Customer.medusa_customer_id and polemarch after_migrate puts it back: the two apps conflict.
- Print format "Polemarch Sale Transfer Order" (on Sales Invoice) prints PAN, bank and DP data from Customer.

## 4. framith_wallet
- One company liability account; no per-wallet account. Wallet named WAL-{customer}.
- Deposit and Withdrawal post JEs with party_type Customer on the liability leg. ERPNext refuses party tags on untyped accounts, which is consistent with 0 tagged wallet GL entries on e16.
- Reservations, fees and Medusa movements post no JE by design, so wallet totals and the GL differ.
- Audit bugs: open reservations show as false mismatches; Frozen wallets count as drift.
- Hooks: customer_wallet_operator_roles, customer_wallet_customer_filter, customer_wallet_audit_log. Credit line: lending Loan per Customer.
- Not built: applying a wallet balance to a Sales Invoice (Mithtech's "deposit now, invoice later").

## 5. Convers8 and Flow Engine
- Campaign audiences: DocType filter, Report (needs a phone column; no source link kept), Tags, CSV. Opt-out and Meta tier limits apply.
- One-off send from code: get_service("send").queue(OutboundMessage(...)) with source "Automation".
- Inbound replies: Convers8 Message with reply_to; apps can listen through the cr8_on_inbound_message hook or doc_events.
- Flow Engine: start(flow, doctype, name) or fire_event; triggers on any DocType; steps Wait (timed), WhatsApp, Email, Set field, Assign, ToDo, App action. No "wait for reply" step, but a reply handler can set a field that trips a stop condition. One flow run per record.
- Party list in Convers8 is fixed to Lead and Customer (CR-1 accepted as cr8-party-hook).

## 6. Pre-existing defects found
1. Investment-class purchases are debited to the Trading inventory account, but Investment sales credit Long-Term Investments. Latent on e16 (all purchases are Stock in Trade).
2. Default Payable with a Customer party, or Default Receivable with a Supplier, throws on JE insert; docs/purchase-cycle.md says it works.
3. Wallet audit bugs (reservations, Frozen wallets); nightly mismatches on e16.
4. Comments call the wallet liability "Payable"; it has no type.
5. Purchase cancel ignores class disposals left by a Portfolio Transfer.
6. COGS JE uses the Polemarch cost center, not the Sale's.
7. The auto-classify job is not scheduled; verify_engines step 19 expects the old default.
8. Raw Aadhaar is stored in plain text on Customer, readable by any Customer reader.
9. "Polemarch KYC Approver" role is never created.
10. medusync v1_7 and polemarch after_migrate fight over medusa_customer_id.
