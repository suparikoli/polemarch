# ADR-010: Parties are paid at once or through their wallet
Status: proposed (G1 rev 3). Owner chose this on 2026-12-12.
- Context: every purchase on e16 is paid through Trade Clearing. Default Payable with a Customer party throws today. TradingParty is Receivable, so it cannot sit on a Payable account.
- Decision: Security Purchase from a TradingParty allows Bank, Cash, Trade Clearing or Wallet only. Default Payable stays for Suppliers. Revisit if credit purchases are needed.
- Consequences: removes a broken option; docs/purchase-cycle.md is corrected.
