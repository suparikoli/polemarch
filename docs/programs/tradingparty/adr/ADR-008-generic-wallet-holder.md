# ADR-008: framith_wallet gets a generic holder
Status: proposed (G1 rev 3).
- Context: all wallets share one untyped liability account; ERPNext refuses party tags on untyped accounts, so the per-party wallet ledger is the Wallet Transaction list, not the GL. Owner: Polemarch wallets belong to TradingParty; Mithtech keeps Customer wallets.
- Decision: Wallet, Deposit, Withdrawal and Transaction get holder_type + holder (Dynamic Link); allowed holder types are a Company setting (default Customer). New wallets are named WAL-{holder_type initials}-{holder}; the 11 existing wallets keep their names. Deposit and Withdrawal JEs stop tagging a party on the untyped account. The audit compares each wallet with its own transactions, and the company total with the GL, and its two false-mismatch bugs are fixed.
- Out of scope: applying a wallet balance to a Sales Invoice (Mithtech follow-up, owner 2026-12-12).
