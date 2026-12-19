# Requirements: tradingparty

Target: e16.mith.tech (live MISPL books), app `polemarch`. Confirmed by the owner in chat on 2026-12-12 (CONFIRM FIRST).

| ID | Requirement | Module |
|---|---|---|
| TP-01 | TradingParty DocType: one record per individual or organisation that Polemarch transacts with. | party |
| TP-02 | Multi-select tags in 6 categories: Share source (Dealer, Broker, Existing Shareholder); Employee-related (Employee, Ex-Employee, ESOP Holder); Institutional (PE Fund, VC Fund, Family Office, AIF); Corporate (Company, Promoter, Founder); Investor (HNI, Angel Investor, Institutional Investor); Intermediary (Wealth Manager, CA, Advisor, Distributor). | party |
| TP-03 | Move every Polemarch customer (groups Polemarch and Dealer) into TradingParty. | party |
| TP-04 | Move their KYC into framith_kyc vault items linked to TradingParty (owner decision 2026-12-12: install framith_kyc on e16, vault only). | party |
| TP-05 | Remove person, KYC and Polemarch data from Customer. TradingParty becomes the ERPNext ledger party (Party Type, Receivable); Polemarch creates no new Customers (owner, 2026-12-12). Old Polemarch Customers are disabled after cut-over, never deleted. | party |
| TP-06 | Wallets belong to TradingParty (generic holder in framith_wallet; Mithtech keeps Customer wallets). Balances and past journal entries stay unchanged. | party |
| TP-07 | Automated accounting (storefront, Security Sale and Purchase, disposal, passbook, dashboard) works from TradingParty; posted history stays unchanged. Open receivables (4 parties, Rs 6,75,498) move by one transfer JE per party. Parties are paid at once or through their wallet; no credit purchases. | party |
| TP-14 | Fix the defects that sit in this path: wallet audit false mismatches, the broken Default Payable/Receivable party combinations, the missing KYC Approver role, the medusa_customer_id conflict, and raw Aadhaar stored in plain text. | party |
| TP-08 | Per-party view of what each party buys and sells, in what quantities and values. | analytics |
| TP-09 | Analytics across parties: by tag, security, period, top buyers and sellers, holders map. | analytics |
| TP-10 | Request for quote for a party, through Convers8 (send) and Flow Engine (when, waits, reminders). | outreach |
| TP-11 | Quote recipients: dealers and brokers, holders of that security, major shareholders (tag, or at least X% of issued shares; X is a setting, default 1%). Exclude the requesting party and parties who hold none of that security and are not dealers or brokers. | outreach |
| TP-12 | Outreach messages to intermediaries (Wealth Manager, CA, Advisor, Distributor, financial advisors) inviting them to deal with Polemarch. | outreach |
| TP-13 | Every data change on e16 has a fresh backup and the owner's explicit yes first. | all |
