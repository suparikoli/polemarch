# ADR-001: TradingParty is the master and the ledger party
Status: proposed (G1 rev 3). Owner chose this on 2026-12-12.
- Context: Polemarch has never raised a Sales Invoice on e16. Only credit sales name a party in the ledger (Debtors, 28 entries). Bank and clearing postings carry no party. ERPNext accepts any Party Type record; one Party Type has one side (Receivable or Payable).
- Decision: register Party Type 'TradingParty' as Receivable. Security Sale and Purchase take party_type TradingParty (or Supplier). Polemarch creates no Customers. Old Polemarch Customers keep their history, are linked from TradingParty.legacy_customer, and are disabled after cut-over.
- Consequences: no vendored change; one master; receivables and statements per TradingParty. Payables to a TradingParty are not possible through ERPNext types (see ADR-010).
